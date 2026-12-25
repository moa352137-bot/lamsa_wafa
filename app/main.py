import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.answering import AnsweringError, answer_question


def _load_allowed_origins() -> list[str]:
    raw = os.getenv("ALLOWED_ORIGINS", "").strip()
    if raw:
        origins = [item.strip() for item in raw.split(",") if item.strip()]
        if origins:
            return origins
    return [
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
    ]


def _find_website_dir() -> Path | None:
    here = Path(__file__).resolve()
    candidates = [
        here.parents[1] / "website",
        here.parents[2] / "website",
    ]
    for path in candidates:
        if (path / "index.html").exists():
            return path
    return None


WEBSITE_DIR = _find_website_dir()

app = FastAPI(
    title="Lamsa RAG API",
    description="إجابات من قاعدة معرفة مركز لمسة وفاء",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_load_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class ActionButton(BaseModel):
    label_ar: str
    label_en: str
    url: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    lang: Literal["ar", "en"] | None = None
    session_id: str | None = Field(default=None, max_length=64)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    actions: list[ActionButton] = Field(default_factory=list)


@app.get("/health")
@app.get("/api/health")
async def health():
    return {"status": "ok", "website_mounted": WEBSITE_DIR is not None}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        answer, sources, actions = await answer_question(
            request.question,
            request.lang,
            session_id=request.session_id,
        )
        return ChatResponse(answer=answer, sources=sources, actions=actions)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None
    except AnsweringError as error:
        raise HTTPException(status_code=503, detail=str(error)) from None


if WEBSITE_DIR is not None:
    @app.get("/", include_in_schema=False)
    async def serve_home():
        return FileResponse(WEBSITE_DIR / "index.html")

    app.mount("/", StaticFiles(directory=WEBSITE_DIR, html=True), name="website")
