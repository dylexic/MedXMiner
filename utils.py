# ============================================================
#  MedXMiner — Utility / Helper Functions
# ============================================================

import re
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from sklearn.feature_extraction.text import TfidfVectorizer
from config import STOP_WORDS


def clean_text(text):
    """Clean and preprocess text for NLP."""
    if not text or str(text) == "nan":
        return ""
    text = re.sub(r"[^a-z\s]", "", str(text).lower())
    text = re.sub(r"\s+", " ", text).strip()
    return " ".join(w for w in text.split() if w not in STOP_WORDS and len(w) > 2)


def make_wordcloud(text, title="", cmap="viridis"):
    """Generate a word cloud figure."""
    if not text.strip():
        return None
    wc = WordCloud(
        width=800, height=400, background_color="white",
        colormap=cmap, max_words=80, collocations=False
    ).generate(text)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=15, fontweight="bold", pad=15)
    return fig


def top_phrases(texts, n=20):
    """Extract top TF-IDF phrases from a list of texts."""
    cl = [clean_text(t) for t in texts if clean_text(t)]
    if len(cl) < 3:
        return []
    try:
        tf = TfidfVectorizer(max_features=1000, ngram_range=(1, 3), min_df=2, max_df=0.95)
        m = tf.fit_transform(cl)
        nm = tf.get_feature_names_out()
        sc = m.sum(axis=0).A1
        return sorted(zip(nm, sc), key=lambda x: x[1], reverse=True)[:n]
    except:
        return []