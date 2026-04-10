import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
from utils import clean_text, make_wordcloud, top_phrases


def render(df):
    st.markdown('<h1 class="main-header">✅ Benefit Miner</h1>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    ft = c1.selectbox("Filter", ["All", "By Drug", "By Condition"], key="bf")
    if ft == "By Drug":
        sel = c2.selectbox("Drug", sorted(df["urlDrugName"].unique()), key="bd")
        adf = df[df["urlDrugName"] == sel]
    elif ft == "By Condition":
        sel = c2.selectbox("Condition", sorted(df["condition"].unique()), key="bc")
        adf = df[df["condition"] == sel]
    else:
        adf = df

    if adf.empty:
        st.warning("No data.")
        return

    c1, c2 = st.columns([2, 1])
    with c1:
        e = adf["effectiveness"].value_counts()
        fig = px.pie(values=e.values, names=e.index, color_discrete_sequence=px.colors.qualitative.Set2, template="plotly_white", title="Effectiveness")
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, True)
    with c2:
        st.metric("Highly Effective", f"{(adf['effectiveness'] == 'Highly Effective').mean() * 100:.1f}%")
        st.metric("Avg Benefit Sentiment", f"{adf['benefitsReview_pol'].mean():.3f}")
        st.metric("Avg Rating", f"{adf['rating'].mean():.1f}")

    st.markdown("---")
    st.subheader("🔑 Most-Mentioned Benefit Terms")
    ph = top_phrases(adf["benefitsReview"].tolist(), 20)
    c1, c2 = st.columns(2)
    if ph:
        with c1:
            pdf = pd.DataFrame(ph, columns=["Phrase", "Score"])
            fig = px.bar(pdf, x="Score", y="Phrase", orientation="h", color="Score", color_continuous_scale="Greens", template="plotly_white")
            fig.update_layout(height=550, coloraxis_showscale=False)
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, True)
    with c2:
        txt = " ".join(adf["benefitsReview"].apply(clean_text))
        fig = make_wordcloud(txt, "Benefits Cloud", "Greens")
        if fig:
            st.pyplot(fig)
            plt.close()