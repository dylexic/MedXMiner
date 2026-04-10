import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from utils import clean_text


def render(df):
    st.markdown('<h1 class="main-header">🤖 Rating Predictor</h1>', unsafe_allow_html=True)

    t1, t2 = st.tabs(["📊 Train", "🔮 Predict"])

    with t1:
        st.info("Classifies as **Positive**(≥7), **Neutral**(4-6), **Negative**(≤3)")
        if st.button("🚀 Train", type="primary"):
            with st.spinner("Training…"):
                m = df[["benefitsReview", "sideEffectsReview", "commentsReview", "rating"]].copy()
                m["text"] = (m["benefitsReview"] + " " + m["sideEffectsReview"] + " " + m["commentsReview"]).apply(clean_text)
                m = m[m["text"].str.len() > 10]
                m["label"] = pd.cut(m["rating"], [0, 3, 6, 10], labels=["Negative", "Neutral", "Positive"])
                m.dropna(subset=["label"], inplace=True)
                if len(m) > 5000:
                    m = m.sample(5000, random_state=42)

                tf = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), min_df=3)
                X = tf.fit_transform(m["text"])
                y = m["label"]
                Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
                clf = GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42)
                clf.fit(Xtr, ytr)
                yp = clf.predict(Xte)
                acc = accuracy_score(yte, yp)

                st.session_state["clf"] = clf
                st.session_state["tfidf"] = tf

                c1, c2 = st.columns(2)
                with c1:
                    st.success(f"✅ Accuracy: **{acc:.1%}**")
                    rpt = classification_report(yte, yp, output_dict=True)
                    st.dataframe(pd.DataFrame(rpt).T.round(3).style.background_gradient(cmap="Greens"), use_container_width=True)
                with c2:
                    cm = confusion_matrix(yte, yp, labels=["Negative", "Neutral", "Positive"])
                    fig = px.imshow(cm, x=["Neg", "Neu", "Pos"], y=["Neg", "Neu", "Pos"], text_auto=True, color_continuous_scale="Blues", template="plotly_white")
                    fig.update_layout(height=380)
                    st.plotly_chart(fig, True)

    with t2:
        if "clf" not in st.session_state:
            st.warning("Train first ↑")
            return
        c1, c2 = st.columns(2)
        ben = c1.text_area("Benefits:", height=90)
        se = c2.text_area("Side effects:", height=90)
        com = st.text_area("Comments:", height=90)
        if st.button("🔮 Predict", type="primary"):
            cb = clean_text(f"{ben} {se} {com}")
            if len(cb) < 5:
                st.warning("Enter more text.")
                return
            Xi = st.session_state["tfidf"].transform([cb])
            pred = st.session_state["clf"].predict(Xi)[0]
            proba = st.session_state["clf"].predict_proba(Xi)[0]
            cls = st.session_state["clf"].classes_
            ic = {"Positive": "🟢", "Neutral": "🟡", "Negative": "🔴"}.get(pred, "⚪")
            st.markdown(f'<div style="text-align:center;padding:1.5rem;background:white;border-radius:12px;box-shadow:0 3px 8px rgba(0,0,0,.1);margin:1rem 0"><h1>{ic} {pred}</h1></div>', unsafe_allow_html=True)
            pdf = pd.DataFrame({"Class": cls, "Probability": proba})
            fig = px.bar(pdf, x="Class", y="Probability", color="Class", color_discrete_map={"Positive": "#27ae60", "Neutral": "#f39c12", "Negative": "#e74c3c"}, text="Probability", template="plotly_white")
            fig.update_traces(texttemplate="%{text:.1%}", textposition="outside")
            fig.update_layout(height=340, showlegend=False, yaxis_range=[0, 1])
            st.plotly_chart(fig, True)