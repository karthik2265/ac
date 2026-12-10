from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from settings import settings  # noqa: F401 — ensures .env is loaded at startup
from routers.admin import router as admin_router
from routers.auth import router as auth_router
from routers.challenges import router as challenges_router
from routers.me import router as me_router
from routers.run import router as run_router

app = FastAPI(title="ac")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(challenges_router)
app.include_router(me_router)
app.include_router(run_router)
