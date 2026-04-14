import numpy as np
from gensim.models import KeyedVectors
from config import MODEL_PATH

_model: KeyedVectors | None = None


def load_model():
    global _model
    print(f"Chargement du modele Word2Vec depuis {MODEL_PATH}...")
    _model = KeyedVectors.load(str(MODEL_PATH))
    print(f"Modele charge: {len(_model)} mots")


def get_model() -> KeyedVectors:
    if _model is None:
        raise RuntimeError("Le modele n'est pas encore charge")
    return _model


def word_exists(word: str) -> bool:
    return word.lower() in get_model()


def get_similarity(word_a: str, word_b: str) -> float:
    model = get_model()
    a = word_a.lower()
    b = word_b.lower()
    if a not in model or b not in model:
        return 0.0
    sim = float(model.similarity(a, b))
    return sim


def get_similarity_score(word_a: str, word_b: str) -> float:
    """Returns similarity as a 0-100 score."""
    sim = get_similarity(word_a, word_b)
    return round(max(0.0, sim * 100), 2)


def get_nearest_words(word: str, topn: int = 1000) -> list[tuple[str, float]]:
    model = get_model()
    w = word.lower()
    if w not in model:
        return []
    return model.most_similar(w, topn=topn)


def get_rank_among_nearest(secret: str, guess: str, topn: int = 1000) -> int | None:
    """Returns the rank of guess among the topn nearest words to secret. None if not in top."""
    nearest = get_nearest_words(secret, topn=topn)
    guess_lower = guess.lower()
    for i, (word, _) in enumerate(nearest):
        if word == guess_lower:
            return i + 1
    return None
