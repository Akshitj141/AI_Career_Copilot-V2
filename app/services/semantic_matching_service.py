"""Computes semantic similarity between resume text and a job description
using Sentence-Transformers embeddings + cosine similarity.

This demonstrates a real embedding-based NLP technique (as opposed to
pure keyword matching) and is a good interview talking point: keyword
matching alone would miss that "built REST APIs" and "developed backend
services" are semantically related even with zero overlapping words.
"""

from functools import lru_cache
import numpy as np

from app.config.settings import get_settings


@lru_cache
def _get_model():
    from sentence_transformers import SentenceTransformer

    settings = get_settings()
    return SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)


def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    denom = (np.linalg.norm(vec_a) * np.linalg.norm(vec_b))
    if denom == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / denom)


def compute_semantic_similarity(resume_text: str, jd_text: str) -> float:
    """Returns a 0-100 semantic similarity score between resume and JD."""
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    try:
        model = _get_model()
        embeddings = model.encode([resume_text, jd_text])
        similarity = _cosine_similarity(embeddings[0], embeddings[1])
        # cosine similarity is typically in [0, 1] for these models; clamp defensively
        similarity = max(0.0, min(1.0, similarity))
        return round(similarity * 100, 1)
    except Exception:
        # Graceful fallback if the model can't be downloaded in this
        # environment (e.g. no internet access) -> use a simple token
        # overlap ratio (Jaccard similarity) instead.
        return _fallback_jaccard_similarity(resume_text, jd_text)


def _fallback_jaccard_similarity(text_a: str, text_b: str) -> float:
    tokens_a = set(text_a.lower().split())
    tokens_b = set(text_b.lower().split())
    if not tokens_a or not tokens_b:
        return 0.0
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return round((len(intersection) / len(union)) * 100, 1)
