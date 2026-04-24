import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router
from app.database.client import create_indexes
from app.utils.logging import configure_logging
from app.utils.env import settings

configure_logging()
logger = logging.getLogger("ai_market_intelligence")

app = FastAPI(
    title="AI-Powered Market Intelligence API",
    description="A backend service for news ingestion, analytics, and trend detection.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def startup_event() -> None:
    create_indexes()
    logger.info("Startup complete: database indexes are ready.")


@app.get("/")
def root() -> dict:
    return {
        "status": "ok",
        "message": "AI-Powered Market Intelligence API is running.",
        "docs": "/api/docs",
    }
