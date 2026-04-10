import streamlit as st
import plotly.graph_objects as go
from textblob import TextBlob


def render(df):
    st.markdown('<h1 class="main-header">💬 Multi-facet Sentiment Analyzer</h1>', unsafe_allow_html=True)

    mode = st.radio("Mode", ["📊 Full Dataset", "💊 By Drug", "🏥 By Condition", "✍️ Custom Text"], horizontal=True)

    if mode == "✍️ Custom Text":
        txt = st.text_area("Paste a drug review:", height=120)
        if txt and st.button("Analyze", type="primary"):
            b = TextBlob(txt)
            p, s = b.sentiment.polarity, b.sentiment.subjectivity
            c1, c2 = st.columns(2)
            with c1:
                l = "Positive" if p > .1 else ("Negative" if p < -.1 else "Neutral")
                co = {"Positive": "success", "Negative": "error", "Neutral": "warning"}
                getattr(st, co[l])(f"**{l}** (polarity={p:.3f})")
                st.info(f"Subjectivity: {s:.3f}")
            with c2:
                fig = go.Figure(go.Indicator(mode="gauge+number", value=p, title={"text": "Polarity"}, gauge={"axis": {"range": [-1, 1]}, "bar": {"color": "#3498db"}, "steps": [{"range": [-1, -.1], "color": "#fadbd8"}, {"range": [-.1, .1], "color": "#fef9e7"}, {"range": [.1, 1], "color": "#d5f5e3"}]}))
                fig.update_layout(height=280)
                st.plotly_chart(fig, True)
        return

    if mode == "💊 By Drug":
        sel = st.selectbox("Drug", sorted(df["urlDrugName"].unique()), key="sd")
        adf = df[df["urlDrugName"] == sel]
    elif mode == "🏥 By Condition":
        sel = st.selectbox("Condition", sorted(df["condition"].unique()), key="sc")
        adf = df[df["condition"] == sel]
    else:
        adf = df

    if adf.empty:
        st.warning("No data.")
        return

    st.markdown("### Facet Sentiment Gauges")
    cols = st.columns(3)
    for (c, t, e), col in zip([("benefitsReview_pol", "Benefits", "✅"), ("sideEffectsReview_pol", "Side Effects", "⚠️"), ("commentsReview_pol", "Comments", "💬")], cols):
        with col:
            v = adf[c].mean()
            fig = go.Figure(go.Indicator(mode="gauge+number+delta", value=round(v, 3), title={"text": f"{e} {t}"}, delta={"reference": 0}, gauge={"axis": {"range": [-1, 1]}, "bar": {"color": "#3498db"}, "steps": [{"range": [-1, -.1], "color": "#fadbd8"}, {"range": [-.1, .1], "color": "#fef9e7"}, {"range": [.1, 1], "color": "#d5f5e3"}]}))
            fig.update_layout(height=270)
            st.plotly_chart(fig, True)

    st.markdown("### Polarity Distributions")
    fig = go.Figure()
    for c, n, co in [("benefitsReview_pol", "Benefits", "#2ecc71"), ("sideEffectsReview_pol", "Side Effects", "#e74c3c"), ("commentsReview_pol", "Comments", "#3498db")]:
        fig.add_trace(go.Violin(y=adf[c], name=n, fillcolor=co, opacity=.6, meanline_visible=True, line_color=co))
    fig.update_layout(template="plotly_white", height=450)
    st.plotly_chart(fig, True)

    st.markdown("### Sentiment by Effectiveness")
    g = adf.groupby("effectiveness").agg(Benefits=("benefitsReview_pol", "mean"), SideEffects=("sideEffectsReview_pol", "mean"), Comments=("commentsReview_pol", "mean")).reset_index()
    fig = go.Figure()
    for c, co in [("Benefits", "#2ecc71"), ("SideEffects", "#e74c3c"), ("Comments", "#3498db")]:
        fig.add_trace(go.Bar(x=g["effectiveness"], y=g[c], name=c, marker_color=co))
    fig.update_layout(barmode="group", template="plotly_white", height=420)
    st.plotly_chart(fig, True)