# ============================================================
#  MedXMiner — Data Loading & Sentiment Computation
# ============================================================

import streamlit as st
import pandas as pd
import os
from textblob import TextBlob


@st.cache_data(show_spinner="Loading dataset …")
def load_data():
    try:
        tr = pd.read_csv("drugLibTrain_raw.tsv", sep="\t")
        te = pd.read_csv("drugLibTest_raw.tsv", sep="\t")
        df = pd.concat([tr, te], ignore_index=True)
    except:
        st.error("❌ Dataset files not found!")
        st.stop()

    if "Unnamed: 0" in df.columns:
        df.drop("Unnamed: 0", axis=1, inplace=True)

    # Load user-submitted reviews if they exist
    if os.path.exists("user_reviews.csv"):
        user_df = pd.read_csv("user_reviews.csv")
        df = pd.concat([df, user_df], ignore_index=True)

    for c in ("benefitsReview", "sideEffectsReview", "commentsReview"):
        df[c] = df[c].fillna("").astype(str)

    df["condition"] = df["condition"].fillna("Unknown").str.strip()
    df["urlDrugName"] = df["urlDrugName"].str.strip().str.title()
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df.dropna(subset=["rating"], inplace=True)
    df["effectiveness"] = df["effectiveness"].fillna("Unknown")
    df["sideEffects"] = df["sideEffects"].fillna("Unknown")
    return df


@st.cache_data(show_spinner="Computing sentiment …")
def add_sentiments(df):
    df = df.copy()
    for col in ("benefitsReview", "sideEffectsReview", "commentsReview"):
        p, s = [], []
        for t in df[col]:
            try:
                b = TextBlob(str(t)).sentiment
                p.append(b.polarity)
                s.append(b.subjectivity)
            except:
                p.append(0.0)
                s.append(0.0)
        df[f"{col}_pol"] = p
        df[f"{col}_sub"] = s

    df["overall_sentiment"] = (
        df["benefitsReview_pol"]
        + df["commentsReview_pol"]
        - df["sideEffectsReview_pol"].abs()
    ) / 3

    df["sentiment_label"] = pd.cut(
        df["overall_sentiment"],
        bins=[-999, -0.1, 0.1, 999],
        labels=["Negative", "Neutral", "Positive"]
    )
    return df