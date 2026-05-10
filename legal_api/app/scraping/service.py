"""Scraping service: CRUD for jobs/logs and scrape orchestration."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.jurisdictions import registry
from app.scraping.base import BaseScraper, ScrapeResult
from app.scraping.models import ScrapeJob, ScrapeLog

logger = logging.getLogger(__name__)


# ── CRUD ──────────────────────────────────────────────────────────────────────

async def list_jobs(db: AsyncSession, jurisdiction_id: uuid.UUID | None = None) -> list[ScrapeJob]:
    stmt = select(ScrapeJob).order_by(ScrapeJob.created_at.desc())
    if jurisdiction_id:
        stmt = stmt.where(ScrapeJob.jurisdiction_id == jurisdiction_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_job(db: AsyncSession, job_id: uuid.UUID) -> ScrapeJob | None:
    result = await db.execute(select(ScrapeJob).where(ScrapeJob.id == job_id))
    return result.scalar_one_or_none()


async def create_job(
    db: AsyncSession, jurisdiction_id: uuid.UUID, source: str
) -> ScrapeJob:
    job = ScrapeJob(jurisdiction_id=jurisdiction_id, source=source, status="pending")
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


async def _is_duplicate(db: AsyncSession, content_hash: str) -> bool:
    result = await db.execute(
        select(ScrapeLog.id)
        .where(ScrapeLog.content_hash == content_hash, ScrapeLog.status == "ingested")
        .limit(1)
    )
    return result.scalar_one_or_none() is not None


# ── Orchestration ─────────────────────────────────────────────────────────────

async def run_scrape(
    db: AsyncSession,
    job: ScrapeJob,
    scraper: BaseScraper,
    jurisdiction_id: str,
    max_documents: Optional[int] = None,
) -> ScrapeJob:
    """Execute a scraper against a jurisdiction, ingesting results into RAG."""
    job.status = "running"
    job.started_at = datetime.now(timezone.utc)
    await db.commit()

    pipeline = await registry.get_or_create(jurisdiction_id)
    found = 0
    ingested = 0
    skipped = 0

    try:
        async for result in scraper.scrape():
            found += 1

            if await _is_duplicate(db, result.content_hash):
                log = ScrapeLog(
                    job_id=job.id,
                    document_title=result.title,
                    source_url=result.source_url,
                    content_hash=result.content_hash,
                    content_type=result.content_type.value,
                    status="skipped_duplicate",
                )
                db.add(log)
                skipped += 1
                logger.debug("Skipped duplicate: %s", result.title)
            else:
                try:
                    await pipeline.ingest_text(result.text, result.filename, blocking=True)
                    log = ScrapeLog(
                        job_id=job.id,
                        document_title=result.title,
                        source_url=result.source_url,
                        content_hash=result.content_hash,
                        content_type=result.content_type.value,
                        status="ingested",
                    )
                    db.add(log)
                    ingested += 1
                    logger.info("Ingested: %s", result.title)
                except Exception as e:
                    log = ScrapeLog(
                        job_id=job.id,
                        document_title=result.title,
                        source_url=result.source_url,
                        content_hash=result.content_hash,
                        content_type=result.content_type.value,
                        status="failed",
                        error=str(e),
                    )
                    db.add(log)
                    logger.error("Failed to ingest %s: %s", result.title, e)

            if found % 10 == 0:
                await db.commit()

            if max_documents and found >= max_documents:
                logger.info("Reached max_documents limit (%d)", max_documents)
                break

        job.status = "done"

    except Exception as e:
        logger.error("Scrape job %s failed: %s", job.id, e)
        job.status = "failed"
        job.error = str(e)
    finally:
        job.documents_found = found
        job.documents_ingested = ingested
        job.documents_skipped = skipped
        job.finished_at = datetime.now(timezone.utc)
        await db.commit()
        await scraper.close()

    return job
