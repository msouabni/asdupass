"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import admin_router
from app.api.auth import authenticate
from app.api.catalog import courses_router, events_router, subjects_router
from app.api.observability import observability_router
from app.api.operations import (
    constraints_router,
    plan_router,
    sessions_router,
    students_router,
)
from app.config import settings
from app.db import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.api_title, version=settings.api_version, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from fastapi import Depends


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "version": settings.api_version}


@app.get("/me", tags=["meta"])
def whoami(role: str = Depends(authenticate)):
    return {"role": role}


api_routers = [
    subjects_router,
    courses_router,
    events_router,
    students_router,
    constraints_router,
    sessions_router,
    plan_router,
    observability_router,
    admin_router,
]

for r in api_routers:
    app.include_router(r, prefix="/api")
