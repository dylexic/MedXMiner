import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from utils import clean_text, make_wordcloud, top_phrases
from config import SIDE_EFFECT_COLORS, SIDE_EFFECT_ORDER


def render(df):
    st.markdown('<h1 class="main-header">⚠️ Side-Effect Miner</h1>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    ft = c1.selectbox("Filter", ["All", "By Drug", "By Condition"], key="sef")
    if ft == "By Drug":
        sel = c2.selectbox("Drug", sorted(df["urlDrugName"].unique()), key="sed")
        adf = df[df["urlDrugName"] == sel]
    elif ft == "By Condition":
        sel = c2.selectbox("Condition", sorted(df["condition"].unique()), key="sec")
        adf = df[df["condition"] == sel]
    else:
        adf = df

    if adf.empty:
        st.warning("No data.")
        return

    sc = adf["sideEffects"].value_counts()

    c1, c2 = st.columns([2, 1])
    with c1:
        fig = go.Figure(go.Bar(x=sc.index, y=sc.values, marker_color=[SIDE_EFFECT_COLORS.get(x, "#95a5a6") for x in sc.index], text=sc.values, textposition="auto"))
        fig.update_layout(template="plotly_white", height=400, xaxis_tickangle=-30)
        st.plotly_chart(fig, True)
    with c2:
        tot = len(adf)
        nse = (adf["sideEffects"] == "No Side Effects").sum()
        sev = adf["sideEffects"].isin(["Severe Side Effects", "Extremely Severe Side Effects"]).sum()
        st.metric("No Side Effects", f"{nse / tot * 100:.1f}%")
        st.metric("Severe/Extreme", f"{sev / tot * 100:.1f}%")

    st.markdown("---")
    st.subheader("🔑 Most-Mentioned Side-Effect Terms")
    ph = top_phrases(adf["sideEffectsReview"].tolist(), 20)
    c1, c2 = st.columns(2)
    if ph:
        with c1:
            pdf = pd.DataFrame(ph, columns=["Phrase", "Score"])
            fig = px.bar(pdf, x="Score", y="Phrase", orientation="h", color="Score", color_continuous_scale="Reds", template="plotly_white")
            fig.update_layout(height=550, coloraxis_showscale=False)
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, True)
    with c2:
        txt = " ".join(adf["sideEffectsReview"].apply(clean_text))
        fig = make_wordcloud(txt, "Side-Effect Cloud", "Reds")
        if fig:
            st.pyplot(fig)
            plt.close()

    st.subheader("📈 Severity vs Rating")
    g = adf.groupby("sideEffects")["rating"].mean().reindex(SIDE_EFFECT_ORDER).dropna().reset_index()
    g.columns = ["Severity", "Avg Rating"]
    fig = px.bar(g, x="Severity", y="Avg Rating", color="Avg Rating", color_continuous_scale="RdYlGn", text="Avg Rating", template="plotly_white")
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(height=400, coloraxis_showscale=False)
    st.plotly_chart(fig, True)