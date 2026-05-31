"""Standalone script to scrape all jurisdictions and ingest into the RAG pipeline.

Usage:
    python scrape_all.py [--source SOURCE] [--max-docs N]

Without --source, creates jurisdictions for all regions and runs all scrapers
that don't require API keys. With --source, runs only that specific scraper.
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
import uuid

os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ.setdefault("SENTENCE_TRANSFORMERS_DEVICE", "cpu")
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OMP_NUM_THREADS"] = "1"

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal, Base, engine
from app.jurisdictions.models import Jurisdiction
from app.scraping.base import Region
from app.scraping import service as scrape_service
from app.scraping.source_registry import get_scraper, AVAILABLE_SOURCES

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("scrape_all")

JURISDICTION_CONFIGS = [
    {
        "name": "Germany",
        "region": "DE",
        "country_code": "DE",
        "content_types": ["statute", "court_decision", "regulation"],
        "sources": ["germany_curated", "germany_statutes", "germany_court"],
    },
    {
        "name": "European Union",
        "region": "EU",
        "country_code": "EU",
        "content_types": ["statute", "court_decision", "regulation"],
        "sources": ["eurlex"],
    },
    {
        "name": "United States — Federal Law",
        "region": "US",
        "country_code": "US",
        "content_types": ["statute", "court_decision", "regulation"],
        "sources": ["usa_govinfo", "usa_courtlistener"],
    },
    {
        "name": "France",
        "region": "FR",
        "country_code": "FR",
        "content_types": ["statute"],
        "sources": ["france"],
    },
    {
        "name": "Italy",
        "region": "IT",
        "country_code": "IT",
        "content_types": ["statute"],
        "sources": ["italy"],
    },
    {
        "name": "Spain",
        "region": "ES",
        "country_code": "ES",
        "content_types": ["statute", "regulation"],
        "sources": ["spain"],
    },
    {
        "name": "Netherlands",
        "region": "NL",
        "country_code": "NL",
        "content_types": ["statute"],
        "sources": ["netherlands"],
    },
]


async def get_or_create_jurisdiction(db: AsyncSession, config: dict) -> Jurisdiction:
    result = await db.execute(
        select(Jurisdiction).where(Jurisdiction.name == config["name"])
    )
    j = result.scalar_one_or_none()
    if j:
        logger.info("Jurisdiction already exists: %s (id=%s)", j.name, j.id)
        return j

    j = Jurisdiction(
        name=config["name"],
        description=f"Legal data for {config['name']}",
        region=config["region"],
        country_code=config["country_code"],
        content_types=config["content_types"],
    )
    db.add(j)
    await db.commit()
    await db.refresh(j)
    logger.info("Created jurisdiction: %s (id=%s)", j.name, j.id)
    return j


def should_skip_source(source: str) -> tuple[bool, str]:
    """Check if a source should be skipped due to missing API keys or known issues."""
    if source == "usa_govinfo" and not os.getenv("GOVINFO_API_KEY"):
        return True, "GOVINFO_API_KEY not set"
    if source == "usa_courtlistener" and not os.getenv("COURTLISTENER_API_TOKEN"):
        return True, "COURTLISTENER_API_TOKEN not set"
    if source == "france" and not os.getenv("LEGIFRANCE_CLIENT_ID"):
        return True, "LEGIFRANCE_CLIENT_ID not set"
    return False, ""


async def run_single_source(source: str, jurisdiction_id: uuid.UUID, max_docs: int | None):
    scraper = get_scraper(source, max_docs=max_docs)
    if scraper is None:
        logger.error("Unknown source: %s", source)
        return

    async with AsyncSessionLocal() as db:
        job = await scrape_service.create_job(db, jurisdiction_id, source)
        logger.info("Starting scrape job %s for source '%s'", job.id, source)

        await scrape_service.run_scrape(
            db, job, scraper, str(jurisdiction_id), max_docs
        )

        logger.info(
            "Job %s finished: status=%s, found=%d, ingested=%d, skipped=%d",
            job.id, job.status, job.documents_found,
            job.documents_ingested, job.documents_skipped,
        )
        if job.error:
            logger.error("Job error: %s", job.error)


async def main(target_source: str | None = None, max_docs: int | None = None):
    # Create tables if they don't exist (idempotent)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("=" * 60)
    logger.info("LEGAL SCRAPING PIPELINE — Starting")
    logger.info("=" * 60)

    if target_source:
        # Run a single source
        config = None
        for jc in JURISDICTION_CONFIGS:
            if target_source in jc["sources"]:
                config = jc
                break

        if not config:
            logger.error("Source '%s' not found in any jurisdiction config", target_source)
            logger.info("Available sources: %s", ", ".join(AVAILABLE_SOURCES))
            return

        async with AsyncSessionLocal() as db:
            j = await get_or_create_jurisdiction(db, config)

        skip, reason = should_skip_source(target_source)
        if skip:
            logger.warning("Skipping %s: %s", target_source, reason)
            return

        await run_single_source(target_source, j.id, max_docs)

    else:
        # Run all sources
        for config in JURISDICTION_CONFIGS:
            async with AsyncSessionLocal() as db:
                j = await get_or_create_jurisdiction(db, config)

            for source in config["sources"]:
                skip, reason = should_skip_source(source)
                if skip:
                    logger.warning("Skipping %s: %s", source, reason)
                    continue

                logger.info("-" * 40)
                logger.info("Running: %s for %s", source, config["name"])
                logger.info("-" * 40)

                try:
                    await run_single_source(source, j.id, max_docs)
                except Exception as e:
                    logger.error("Source %s failed: %s", source, e)
                    continue

    logger.info("=" * 60)
    logger.info("LEGAL SCRAPING PIPELINE — Complete")
    logger.info("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape legal data from all jurisdictions")
    parser.add_argument("--source", type=str, default=None, help=f"Run only this source. Options: {', '.join(AVAILABLE_SOURCES)}")
    parser.add_argument("--max-docs", type=int, default=None, help="Max documents per source (for testing)")
    args = parser.parse_args()

    asyncio.run(main(args.source, args.max_docs))
