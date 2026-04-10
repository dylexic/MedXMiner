import streamlit as st
import plotly.express as px


def render(df):
    st.markdown('<h1 class="main-header">🏥 Condition Analyzer</h1>', unsafe_allow_html=True)

    conds = df["condition"].value_counts()
    conds = conds[conds >= 5].index.tolist()
    cond = st.selectbox("Condition", sorted(conds))
    cd = df[df["condition"] == cond]
    if cd.empty:
        st.warning("No data.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Reviews", len(cd))
    c2.metric("Drugs", cd["urlDrugName"].nunique())
    c3.metric("Avg Rating", f"{cd['rating'].mean():.1f}")
    b = cd.groupby("urlDrugName")["rating"].mean()
    b = b[cd.groupby("urlDrugName")["rating"].count() >= 2]
    c4.metric("Best Drug", b.idxmax() if len(b) else "N/A")

    st.markdown("---")
    st.subheader("🏆 Drug Rankings")
    g = cd.groupby("urlDrugName").agg(AvgRating=("rating", "mean"), Reviews=("rating", "count"), BenSent=("benefitsReview_pol", "mean"), SESent=("sideEffectsReview_pol", "mean"), ComSent=("commentsReview_pol", "mean")).round(3)
    g = g[g["Reviews"] >= 2]
    g["Composite"] = (g["AvgRating"] / 10 * .4 + g["BenSent"].clip(-1, 1) * .3 + (1 - g["SESent"].abs()) * .15 + g["ComSent"].clip(-1, 1) * .15).round(3)
    g = g.sort_values("Composite", ascending=False)
    st.dataframe(g.style.background_gradient(cmap="RdYlGn", subset=["AvgRating", "Composite"]), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        t = g.head(10).reset_index()
        fig = px.bar(t, x="AvgRating", y="urlDrugName", orientation="h", color="Composite", color_continuous_scale="Greens", template="plotly_white", title="Top 10")
        fig.update_layout(height=400)
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, True)
    with c2:
        ef = cd["effectiveness"].value_counts()
        fig = px.pie(values=ef.values, names=ef.index, title="Effectiveness", color_discrete_sequence=px.colors.qualitative.Set2, template="plotly_white")
        fig.update_layout(height=400)
        st.plotly_chart(fig, True)

    if len(g):
        b = g.index[0]
        bd = g.iloc[0]
        st.markdown(f'<div class="insight-box"><h3>💡 Top Recommendation for {cond}</h3><h2>🏆 {b}</h2><ul><li>Avg Rating: <b>{bd["AvgRating"]:.1f}/10</b></li><li>Reviews: <b>{int(bd["Reviews"])}</b></li><li>Composite: <b>{bd["Composite"]:.3f}</b></li></ul><em>⚠️ Based on patient reviews only.</em></div>', unsafe_allow_html=True)