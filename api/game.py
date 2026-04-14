import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime

from config import TARGET_WORDS_PATH, TOP_N_NEAREST
from api.embeddings import get_similarity_score, get_rank_among_nearest, word_exists

_games: dict[str, "Game"] = {}
_target_words: list[str] = []


def load_target_words():
    global _target_words
    with open(TARGET_WORDS_PATH, "r", encoding="utf-8") as f:
        _target_words = [line.strip().lower() for line in f if line.strip()]
    print(f"{len(_target_words)} mots cibles charges")


def get_temperature(score: float) -> str:
    if score >= 99.99:
        return "found"
    if score >= 85:
        return "burning"
    if score >= 70:
        return "very-hot"
    if score >= 55:
        return "hot"
    if score >= 40:
        return "warm"
    if score >= 25:
        return "cool"
    if score >= 10:
        return "cold"
    return "freezing"


@dataclass
class Guess:
    word: str
    score: float
    temperature: str
    rank: int | None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Game:
    game_id: str
    secret_word: str
    guesses: list[Guess] = field(default_factory=list)
    solved: bool = False
    hint_used: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def guess_word(self, word: str) -> Guess | None:
        word_lower = word.lower().strip()
        if not word_lower:
            return None

        if not word_exists(word_lower):
            return None

        for g in self.guesses:
            if g.word == word_lower:
                return g

        if word_lower == self.secret_word:
            score = 100.0
            rank = 0
        else:
            score = get_similarity_score(self.secret_word, word_lower)
            rank = get_rank_among_nearest(self.secret_word, word_lower, topn=TOP_N_NEAREST)

        temperature = get_temperature(score)
        guess = Guess(word=word_lower, score=score, temperature=temperature, rank=rank)
        self.guesses.append(guess)

        if score >= 99.99:
            self.solved = True

        return guess


def new_game(word: str | None = None) -> Game:
    game_id = str(uuid.uuid4())[:8]
    secret = word.lower().strip() if word else random.choice(_target_words)
    game = Game(game_id=game_id, secret_word=secret)
    _games[game_id] = game
    return game


def get_game(game_id: str) -> Game | None:
    return _games.get(game_id)
