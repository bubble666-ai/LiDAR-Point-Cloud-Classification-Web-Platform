"""FastAPI application entrypoint wiring configuration and routers."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.src.api.routes import router as api_router
from backend.src.core.config import Environment, get_settings
from backend.src.core.logger import setup_logging

settings = get_settings()
setup_logging(settings)

docs_enabled = settings.environment != Environment.PROD

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs" if docs_enabled else None,
    redoc_url="/redoc" if docs_enabled else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/", summary="Root redirect")
async def root() -> dict[str, str]:
    """Provide a friendly root response with service metadata."""
    return {"message": f"{settings.app_name} is running."}
