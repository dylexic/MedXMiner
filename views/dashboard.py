import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


def render(df):
    st.markdown('<h1 class="main-header">💊 Multi-facet Medication Experience Miner</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Comprehensive NLP analysis of drug reviews — benefits, side effects, effectiveness &amp; patient sentiment</p>', unsafe_allow_html=True)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Reviews", f"{len(df):,}")
    c2.metric("Drugs", f"{df['urlDrugName'].nunique():,}")
    c3.metric("Conditions", f"{df['condition'].nunique():,}")
    c4.metric("Avg Rating", f"{df['rating'].mean():.1f}/10")
    c5.metric("Positive%", f"{(df['sentiment_label'] == 'Positive').mean() * 100:.1f}%")

    st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📊 Rating Distribution")
        fig = px.histogram(df, x="rating", nbins=10, color_discrete_sequence=["#3498db"], template="plotly_white")
        fig.update_layout(bargap=0.1, height=380)
        st.plotly_chart(fig, True)

    with c2:
        st.subheader("💪 Effectiveness Breakdown")
        e = df["effectiveness"].value_counts()
        fig = px.pie(values=e.values, names=e.index, color_discrete_sequence=px.colors.qualitative.Set2, template="plotly_white")
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🏥 Top 15 Conditions")
        tc = df["condition"].value_counts().head(15)
        fig = px.bar(x=tc.values, y=tc.index, orientation="h", color=tc.values, color_continuous_scale="Blues", template="plotly_white")
        fig.update_layout(height=480, coloraxis_showscale=False)
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, True)

    with c2:
        st.subheader("⚠️ Side-Effect Severity")
        from config import SIDE_EFFECT_COLORS
        se = df["sideEffects"].value_counts()
        fig = px.bar(x=se.index, y=se.values, color=se.index, color_discrete_map=SIDE_EFFECT_COLORS, template="plotly_white")
        fig.update_layout(height=480, showlegend=False, xaxis_tickangle=-35)
        st.plotly_chart(fig, True)

    st.subheader("📈 Rating vs Sentiment Across Facets")
    av = df.groupby("rating").agg(
        Benefits=("benefitsReview_pol", "mean"),
        SideEffects=("sideEffectsReview_pol", "mean"),
        Comments=("commentsReview_pol", "mean")
    ).reset_index()
    fig = go.Figure()
    for c, co in [("Benefits", "#2ecc71"), ("SideEffects", "#e74c3c"), ("Comments", "#3498db")]:
        fig.add_trace(go.Scatter(x=av["rating"], y=av[c], name=c, line=dict(color=co, width=3), mode="lines+markers"))
    fig.update_layout(template="plotly_white", height=420, xaxis_title="Rating", yaxis_title="Avg Sentiment Polarity", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig, True)