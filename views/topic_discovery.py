import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation
from utils import clean_text


def render(df):
    st.markdown('<h1 class="main-header">🧠 Topic Discovery</h1>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    rev = c1.selectbox("Facet", ["benefitsReview", "sideEffectsReview", "commentsReview"])
    nt = c2.slider("Topics", 3, 10, 5)
    nw = c3.slider("Words/topic", 5, 15, 8)

    if st.button("🔍 Discover", type="primary"):
        with st.spinner("Running LDA…"):
            import random
            texts = [clean_text(t) for t in df[rev] if clean_text(t)]
            if len(texts) < 20:
                st.warning("Not enough text.")
                return
            if len(texts) > 5000:
                texts = random.sample(texts, 5000)

            cv = CountVectorizer(max_features=2000, min_df=5, max_df=.9, ngram_range=(1, 2))
            dtm = cv.fit_transform(texts)
            lda = LatentDirichletAllocation(n_components=nt, random_state=42, max_iter=20, learning_method="online")
            lda.fit(dtm)
            nm = cv.get_feature_names_out()

            st.markdown("### Discovered Topics")
            cols = st.columns(min(nt, 3))
            for ti, topic in enumerate(lda.components_):
                idx = topic.argsort()[:-nw - 1:-1]
                wdf = pd.DataFrame([(nm[i], round(topic[i], 2)) for i in idx], columns=["Word", "Weight"])
                with cols[ti % len(cols)]:
                    st.markdown(f"#### Topic {ti + 1}")
                    fig = px.bar(wdf, x="Weight", y="Word", orientation="h", color="Weight", color_continuous_scale="Viridis", template="plotly_white")
                    fig.update_layout(height=280, coloraxis_showscale=False)
                    fig.update_yaxes(autorange="reversed")
                    st.plotly_chart(fig, True)

            st.markdown("### Topic Word Clouds")
            cols = st.columns(min(nt, 3))
            for ti, topic in enumerate(lda.components_):
                idx = topic.argsort()[:-30 - 1:-1]
                ww = {nm[i]: topic[i] for i in idx}
                wc = WordCloud(width=400, height=250, background_color="white", colormap="viridis", max_words=30).generate_from_frequencies(ww)
                fig2, ax = plt.subplots(figsize=(6, 4))
                ax.imshow(wc, interpolation="bilinear")
                ax.axis("off")
                ax.set_title(f"Topic {ti + 1}", fontsize=13, fontweight="bold")
                with cols[ti % len(cols)]:
                    st.pyplot(fig2)
                    plt.close()