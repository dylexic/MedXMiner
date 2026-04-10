import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


def render(df):
    st.markdown('<h1 class="main-header">📊 Drug Comparator</h1>', unsafe_allow_html=True)

    cm = st.radio("Mode", ["By Condition", "Manual"], horizontal=True)
    if cm == "By Condition":
        conds = sorted(df["condition"].value_counts().head(50).index)
        cond = st.selectbox("Condition", conds)
        dp = df.loc[df["condition"] == cond, "urlDrugName"].value_counts()
        dp = dp[dp >= 3].index.tolist()
        if len(dp) < 2:
            st.warning("Need ≥2 drugs.")
            return
        drugs = st.multiselect("Drugs", dp, default=dp[:min(4, len(dp))])
    else:
        drugs = st.multiselect("Drugs", sorted(df["urlDrugName"].unique()))

    if len(drugs) < 2:
        st.info("Select ≥2 drugs.")
        return

    cd = df[df["urlDrugName"].isin(drugs)]

    st.subheader("Summary")
    g = cd.groupby("urlDrugName").agg(AvgRating=("rating", "mean"), Reviews=("rating", "count"), BenSent=("benefitsReview_pol", "mean"), SESent=("sideEffectsReview_pol", "mean"), ComSent=("commentsReview_pol", "mean")).round(3)
    st.dataframe(g.style.background_gradient(cmap="RdYlGn"), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(cd, x="urlDrugName", y="rating", color="urlDrugName", template="plotly_white", title="Ratings")
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, True)
    with c2:
        ec = cd.groupby(["urlDrugName", "effectiveness"]).size().reset_index(name="n")
        fig = px.bar(ec, x="urlDrugName", y="n", color="effectiveness", barmode="group", template="plotly_white", color_discrete_sequence=px.colors.qualitative.Set2, title="Effectiveness")
        fig.update_layout(height=400)
        st.plotly_chart(fig, True)

    st.subheader("🎯 Multi-facet Radar")
    cats = ["Benefit", "Comment", "Rating", "Low SE%", "Effective%"]
    fig = go.Figure()
    for d in drugs:
        dd = cd[cd["urlDrugName"] == d]
        v = [dd["benefitsReview_pol"].mean(), dd["commentsReview_pol"].mean(), dd["rating"].mean() / 10, dd["sideEffects"].isin(["No Side Effects", "Mild Side Effects"]).mean(), dd["effectiveness"].isin(["Highly Effective", "Considerably Effective"]).mean()]
        v.append(v[0])
        fig.add_trace(go.Scatterpolar(r=v, theta=cats + [cats[0]], fill="toself", name=d, opacity=.55))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), template="plotly_white", height=500)
    st.plotly_chart(fig, True)