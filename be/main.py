from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from settings import settings  # noqa: F401 — ensures .env is loaded at startup
from routers.challenges import router as challenges_router

app = FastAPI(title="ac")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(challenges_router)
