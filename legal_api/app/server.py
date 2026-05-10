"""FastAPI application: lifespan, CORS, route registration."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.auth.router import router as auth_router
from app.database import AsyncSessionLocal, Base, engine
from app.jurisdictions import registry
from app.jurisdictions.models import Jurisdiction  # noqa: F401 — needed for Base metadata
from app.auth.models import User  # noqa: F401 — needed for Base metadata
from app.jurisdictions.router import router as jurisdiction_router
from app.jurisdictions.service import list_jurisdictions
from app.scraping.models import ScrapeJob, ScrapeLog  # noqa: F401 — needed for Base metadata
from app.scraping.router import router as scraping_router
from app.scraping.scheduler import scheduler as scrape_scheduler
from app.search.router import router as search_router
from app.compliance.router import router as compliance_router

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables (idempotent; use alembic for production migrations)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Warm up pipelines for all existing jurisdictions
    async with AsyncSessionLocal() as db:
        jurisdictions = await list_jurisdictions(db)
        for j in jurisdictions:
            try:
                await registry.get_or_create(str(j.id))
            except Exception as e:
                logger.warning("Could not warm up pipeline for %s: %s", j.name, e)

    scrape_scheduler.start()

    logger.info("Legal API ready. %d jurisdiction(s) loaded.", len(jurisdictions))
    yield

    scrape_scheduler.shutdown()


app = FastAPI(
    title="Legal API",
    description="Graph-augmented legal document RAG with user authentication and jurisdiction management",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(jurisdiction_router)
app.include_router(scraping_router)
app.include_router(search_router)
app.include_router(compliance_router)


@app.get("/api/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok", "service": "legal-api"}
