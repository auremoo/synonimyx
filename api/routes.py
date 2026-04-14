from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.game import new_game, get_game
from api.embeddings import word_exists

router = APIRouter(prefix="/api")


class GuessRequest(BaseModel):
    word: str


class NewGameResponse(BaseModel):
    game_id: str
    message: str


class GuessResponse(BaseModel):
    word: str
    score: float
    temperature: str
    rank: int | None
    is_correct: bool
    already_guessed: bool = False


@router.post("/game/new", response_model=NewGameResponse)
def create_game():
    game = new_game()
    return NewGameResponse(game_id=game.game_id, message="Nouvelle partie commencee !")


@router.post("/game/{game_id}/guess", response_model=GuessResponse)
def make_guess(game_id: str, req: GuessRequest):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Partie introuvable")

    if game.solved:
        raise HTTPException(status_code=400, detail="Partie deja terminee")

    word = req.word.lower().strip()
    if not word:
        raise HTTPException(status_code=400, detail="Mot vide")

    if not word_exists(word):
        raise HTTPException(status_code=400, detail="Mot inconnu du vocabulaire")

    # Check if already guessed
    for g in game.guesses:
        if g.word == word:
            return GuessResponse(
                word=g.word,
                score=g.score,
                temperature=g.temperature,
                rank=g.rank,
                is_correct=g.score >= 99.99,
                already_guessed=True,
            )

    guess = game.guess_word(word)
    if guess is None:
        raise HTTPException(status_code=400, detail="Erreur lors du traitement")

    return GuessResponse(
        word=guess.word,
        score=guess.score,
        temperature=guess.temperature,
        rank=guess.rank,
        is_correct=guess.score >= 99.99,
    )


@router.get("/game/{game_id}")
def get_game_state(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Partie introuvable")

    guesses_sorted = sorted(
        [
            {
                "word": g.word,
                "score": g.score,
                "temperature": g.temperature,
                "rank": g.rank,
            }
            for g in game.guesses
        ],
        key=lambda x: x["score"],
        reverse=True,
    )

    return {
        "game_id": game.game_id,
        "solved": game.solved,
        "num_guesses": len(game.guesses),
        "guesses": guesses_sorted,
        "created_at": game.created_at,
    }


@router.get("/game/{game_id}/give-up")
def give_up(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Partie introuvable")

    game.solved = True
    return {"secret_word": game.secret_word, "num_guesses": len(game.guesses)}


@router.post("/game/{game_id}/hint")
def get_hint(game_id: str):
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Partie introuvable")

    if game.solved:
        raise HTTPException(status_code=400, detail="Partie deja terminee")

    if game.hint_used:
        raise HTTPException(status_code=400, detail="Tu as deja utilise ton indice pour cette partie !")

    game.hint_used = True

    from api.embeddings import get_nearest_words

    nearest = get_nearest_words(game.secret_word, topn=50)
    guessed_words = {g.word for g in game.guesses}

    for word, score in nearest:
        if word not in guessed_words and word != game.secret_word:
            hint_score = round(max(0.0, score * 100), 2)
            return {"hint_word": word, "hint_score": hint_score}

    return {"hint_word": None, "message": "Pas d'indice disponible"}
