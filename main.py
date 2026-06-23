# Synonimyx — Auteur : Aurélien Moote - Moo - 2026 — Licence MIT
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from api.routes import router
from api.embeddings import load_model
from api.game import load_target_words


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model()
    load_target_words()
    yield


app = FastAPI(title="Synonimyx", lifespan=lifespan)
app.include_router(router)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
