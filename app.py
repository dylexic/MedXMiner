import streamlit as st
from config import CSS
from data_loader import load_data, add_sentiments
from views import (
    dashboard,
    drug_explorer,
    sentiment_analyzer,
    side_effect_miner,
    benefit_miner,
    drug_comparator,
    condition_analyzer,
    topic_discovery,
    rating_predictor,
    submit_review,
    report_generator
)

st.set_page_config(
    page_title="MedXMiner",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(CSS, unsafe_allow_html=True)

st.sidebar.markdown("## 💊 MedXMiner")
st.sidebar.markdown("---")

page = st.sidebar.radio("Navigation", [
    "🏠 Dashboard",
    "🔍 Drug Explorer",
    "💬 Sentiment Analyzer",
    "⚠️ Side-Effect Miner",
    "✅ Benefit Miner",
    "📊 Drug Comparator",
    "🏥 Condition Analyzer",
    "🧠 Topic Discovery",
    "🤖 Rating Predictor",
    "📝 Submit Review",
    "📋 Report Generator"
])

df = load_data()
df = add_sentiments(df)

st.sidebar.markdown("---")
st.sidebar.markdown(f"**{len(df):,} reviews | {df['urlDrugName'].nunique():,} drugs | {df['condition'].nunique():,} conditions**")

PAGES = {
    "🏠 Dashboard": dashboard,
    "🔍 Drug Explorer": drug_explorer,
    "💬 Sentiment Analyzer": sentiment_analyzer,
    "⚠️ Side-Effect Miner": side_effect_miner,
    "✅ Benefit Miner": benefit_miner,
    "📊 Drug Comparator": drug_comparator,
    "🏥 Condition Analyzer": condition_analyzer,
    "🧠 Topic Discovery": topic_discovery,
    "🤖 Rating Predictor": rating_predictor,
    "📝 Submit Review": submit_review,
    "📋 Report Generator": report_generator
}

PAGES[page].render(df)