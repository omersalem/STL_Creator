"""FastAPI application factory for AI STL Studio."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger

from backend.app.api.endpoints import router as api_router
from backend.app.core.config import JOBS_DIR, OUTPUT_DIR
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging import setup_logging


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    setup_logging()

    app = FastAPI(
        title="AI STL Studio",
        description=(
            "Local-first companion for Codex Desktop and Antigravity Desktop. "
            "Prepares engineering jobs for AI execution — no cloud, no API keys."
        ),
        version="2.0.0",
    )

    # CORS — allow all origins for local desktop usage
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Serve job output files as static assets so the frontend can download them
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    app.mount(
        "/static/jobs",
        StaticFiles(directory=str(JOBS_DIR.resolve())),
        name="jobs",
    )
    app.mount(
        "/static/output",
        StaticFiles(directory=str(OUTPUT_DIR.resolve())),
        name="output",
    )
    logger.info(f"Mounted /static/jobs -> {JOBS_DIR.resolve()}")
    logger.info(f"Mounted /static/output -> {OUTPUT_DIR.resolve()}")

    # Register API routes
    app.include_router(api_router, prefix="/api")
    logger.info("Registered API routes under /api")

    # Register custom exception handlers
    register_exception_handlers(app)

    return app


app = create_app()
