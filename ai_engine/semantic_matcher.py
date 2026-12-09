from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def similarity(left: str, right: str) -> float:
    """Offline baseline similarity (0–100). Optional transformer adapter can replace this."""
    try:
        x = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform([left, right])
        return round(float(cosine_similarity(x[0:1], x[1:2])[0][0] * 100), 2)
    except ValueError:
        return 0.0
