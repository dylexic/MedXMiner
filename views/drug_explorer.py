import streamlit as st
import plotly.express as px
import matplotlib.pyplot as plt
from utils import clean_text, make_wordcloud


def render(df):
    st.markdown('<h1 class="main-header">🔍 Drug Explorer</h1>', unsafe_allow_html=True)

    drug = st.selectbox("Select a drug", sorted(df["urlDrugName"].unique()))
    dd = df[df["urlDrugName"] == drug]
    if dd.empty:
        st.warning("No reviews.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Reviews", len(dd))
    c2.metric("Avg Rating", f"{dd['rating'].mean():.1f}")
    c3.metric("Conditions", dd["condition"].nunique())
    me = dd["effectiveness"].mode()
    c4.metric("Effectiveness", me.iloc[0] if len(me) else "N/A")
    st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        cc = dd["condition"].value_counts().head(10)
        fig = px.bar(x=cc.values, y=cc.index, orientation="h", color_discrete_sequence=["#3498db"], template="plotly_white")
        fig.update_layout(height=380)
        st.plotly_chart(fig, True)
    with c2:
        fig = px.histogram(dd, x="rating", nbins=10, color_discrete_sequence=["#2ecc71"], template="plotly_white")
        fig.update_layout(height=380)
        st.plotly_chart(fig, True)

    c1, c2 = st.columns(2)
    with c1:
        se = dd["sideEffects"].value_counts()
        fig = px.pie(values=se.values, names=se.index, color_discrete_sequence=px.colors.qualitative.Set2, template="plotly_white", title="Side-Effect Severity")
        fig.update_layout(height=380)
        st.plotly_chart(fig, True)
    with c2:
        ef = dd["effectiveness"].value_counts()
        fig = px.pie(values=ef.values, names=ef.index, color_discrete_sequence=px.colors.qualitative.Pastel, template="plotly_white", title="Effectiveness")
        fig.update_layout(height=380)
        st.plotly_chart(fig, True)

    st.subheader("☁️ Word Clouds")
    cols = st.columns(3)
    for (c, t, cm), col in zip([("benefitsReview", "Benefits", "Greens"), ("sideEffectsReview", "Side Effects", "Reds"), ("commentsReview", "Comments", "Blues")], cols):
        with col:
            txt = " ".join(dd[c].apply(clean_text))
            fig = make_wordcloud(txt, t, cm)
            if fig:
                st.pyplot(fig)
                plt.close()
            else:
                st.info(f"No {t.lower()} text")

    st.subheader("📝 Sample Reviews")
    for _, r in dd.head(5).iterrows():
        with st.expander(f"{r['condition']} — ⭐ {r['rating']}/10"):
            st.markdown(f"**Effectiveness:** {r['effectiveness']} | **Side Effects:** {r['sideEffects']}")
            st.markdown(f"**Benefits:** {r['benefitsReview']}")
            st.markdown(f"**Side Effects Review:** {r['sideEffectsReview']}")
            st.markdown(f"**Comments:** {r['commentsReview']}")