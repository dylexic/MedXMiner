import streamlit as st
import pandas as pd
import os
from textblob import TextBlob
from config import EFFECTIVENESS_OPTIONS, SIDE_EFFECT_ORDER


def render(df):
    st.markdown('<h1 class="main-header">📝 Submit a Drug Review</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Share your medication experience — new drugs are added automatically</p>', unsafe_allow_html=True)

    existing_drugs = sorted(df["urlDrugName"].unique().tolist())
    existing_conditions = sorted(df["condition"].unique().tolist())

    st.markdown("### 💊 Drug Information")
    c1, c2 = st.columns(2)
    drug_choice = c1.radio("Drug exists in database?", ["Yes — Select from list", "No — Add new drug"], key="drug_toggle")
    cond_choice = c2.radio("Condition exists in database?", ["Yes — Select from list", "No — Add new condition"], key="cond_toggle")

    c1, c2 = st.columns(2)
    if drug_choice == "Yes — Select from list":
        drug_name = c1.selectbox("Select Drug", existing_drugs, key="submit_drug_sel")
    else:
        drug_name = c1.text_input("Enter New Drug Name", placeholder="e.g. Paracetamol", key="submit_drug_new")

    if cond_choice == "Yes — Select from list":
        condition = c2.selectbox("Select Condition", existing_conditions, key="submit_cond_sel")
    else:
        condition = c2.text_input("Enter New Condition", placeholder="e.g. Migraine", key="submit_cond_new")

    st.markdown("---")

    with st.form("review_form", clear_on_submit=True):
        st.markdown("### ⭐ Ratings")
        c1, c2, c3 = st.columns(3)
        rating = c1.slider("Overall Rating", 1, 10, 5)
        effectiveness = c2.selectbox("Effectiveness", EFFECTIVENESS_OPTIONS)
        side_effect_level = c3.selectbox("Side Effect Severity", SIDE_EFFECT_ORDER)

        st.markdown("---")
        st.markdown("### 💬 Your Review")
        benefits_text = st.text_area("✅ Benefits — What helped?", height=100, placeholder="e.g. Reduced my pain significantly...")
        side_effects_text = st.text_area("⚠️ Side Effects — Negative effects?", height=100, placeholder="e.g. Mild nausea...")
        comments_text = st.text_area("💬 Comments — Overall experience?", height=100, placeholder="e.g. Good medication overall...")

        st.markdown("---")
        submitted = st.form_submit_button("📤 Submit Review", type="primary", use_container_width=True)

    if submitted:
        errors = []
        if not drug_name or drug_name.strip() == "":
            errors.append("Drug name is required")
        if not condition or condition.strip() == "":
            errors.append("Condition is required")
        if not benefits_text.strip() and not side_effects_text.strip() and not comments_text.strip():
            errors.append("Please write at least one review field")
        if errors:
            for e in errors:
                st.error(f"❌ {e}")
            return

        drug_name = drug_name.strip().title()
        condition = condition.strip()

        new_review = pd.DataFrame([{
            "urlDrugName": drug_name,
            "condition": condition,
            "rating": float(rating),
            "effectiveness": effectiveness,
            "sideEffects": side_effect_level,
            "benefitsReview": benefits_text.strip(),
            "sideEffectsReview": side_effects_text.strip(),
            "commentsReview": comments_text.strip()
        }])

        review_file = "user_reviews.csv"
        if os.path.exists(review_file):
            existing = pd.read_csv(review_file)
            updated = pd.concat([existing, new_review], ignore_index=True)
        else:
            updated = new_review
        updated.to_csv(review_file, index=False)

        is_new_drug = drug_name not in df["urlDrugName"].values
        st.cache_data.clear()

        if is_new_drug:
            st.success(f"✅ **{drug_name}** added as a NEW drug with your review!")
        else:
            st.success(f"✅ Review for **{drug_name}** submitted!")

        st.markdown("### 📋 Your Review")
        c1, c2, c3 = st.columns(3)
        c1.metric("Drug", drug_name)
        c2.metric("Rating", f"{rating}/10")
        c3.metric("Effectiveness", effectiveness)

        st.markdown("---")
        st.markdown("### 🤖 Instant AI Analysis")
        c1, c2, c3 = st.columns(3)
        for text, col, label in [(benefits_text, c1, "Benefits"), (side_effects_text, c2, "Side Effects"), (comments_text, c3, "Comments")]:
            if text.strip():
                p = TextBlob(text).sentiment.polarity
                with col:
                    sl = "Positive" if p > .1 else ("Negative" if p < -.1 else "Neutral")
                    icon = {"Positive": "🟢", "Negative": "🔴", "Neutral": "🟡"}[sl]
                    st.markdown(f"**{label} Sentiment**")
                    st.markdown(f"### {icon} {sl}")
                    st.caption(f"Polarity: {p:.3f}")

    st.markdown("---")
    st.markdown("### 📚 User-Submitted Reviews")
    if os.path.exists("user_reviews.csv"):
        user_df = pd.read_csv("user_reviews.csv")
        st.dataframe(user_df.style.background_gradient(cmap="RdYlGn", subset=["rating"]), use_container_width=True)
        st.caption(f"Total: {len(user_df)} reviews")
        csv = user_df.to_csv(index=False)
        st.download_button("📥 Download User Reviews", csv, "user_reviews.csv", "text/csv", use_container_width=True)
    else:
        st.info("No user reviews yet. Be the first! ☝️")