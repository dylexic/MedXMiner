import streamlit as st
import pandas as pd
import plotly.express as px


def render(df):
    st.markdown('<h1 class="main-header">📋 Report Generator</h1>', unsafe_allow_html=True)

    rt = st.selectbox("Scope", ["Drug", "Condition", "Full Dataset"])
    if rt == "Drug":
        sel = st.selectbox("Drug", sorted(df["urlDrugName"].unique()), key="rd")
        rdf = df[df["urlDrugName"] == sel]
        title = f"Drug Report — {sel}"
    elif rt == "Condition":
        sel = st.selectbox("Condition", sorted(df["condition"].unique()), key="rc")
        rdf = df[df["condition"] == sel]
        title = f"Condition Report — {sel}"
    else:
        rdf = df
        title = "Full Dataset Summary"

    if st.button("📋 Generate", type="primary"):
        st.markdown(f"## {title}")
        st.caption(f"Generated {pd.Timestamp.now().strftime('%B %d, %Y %H:%M')}")
        st.markdown("---")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Reviews", f"{len(rdf):,}")
        c2.metric("Drugs", rdf["urlDrugName"].nunique())
        c3.metric("Avg Rating", f"{rdf['rating'].mean():.2f}")
        c4.metric("Median", f"{rdf['rating'].median():.1f}")

        c1, c2 = st.columns(2)
        with c1:
            fig = px.histogram(rdf, x="rating", nbins=10, color_discrete_sequence=["#3498db"], template="plotly_white")
            fig.update_layout(height=340)
            st.plotly_chart(fig, True)
        with c2:
            ef = rdf["effectiveness"].value_counts()
            fig = px.pie(values=ef.values, names=ef.index, color_discrete_sequence=px.colors.qualitative.Set2, template="plotly_white")
            fig.update_layout(height=340)
            st.plotly_chart(fig, True)

        sdf = pd.DataFrame({
            "Facet": ["Benefits", "Side Effects", "Comments"],
            "Polarity": [rdf["benefitsReview_pol"].mean(), rdf["sideEffectsReview_pol"].mean(), rdf["commentsReview_pol"].mean()],
            "Subjectivity": [rdf["benefitsReview_sub"].mean(), rdf["sideEffectsReview_sub"].mean(), rdf["commentsReview_sub"].mean()]
        }).round(4)
        st.dataframe(sdf, use_container_width=True)