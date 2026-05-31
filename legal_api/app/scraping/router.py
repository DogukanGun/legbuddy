"""Scraping admin routes: trigger, list, inspect scrape jobs, and manage schedules."""

from __future__ import annotations

import asyncio
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.auth.dependencies import get_admin_user
from app.auth.models import User
from app.database import get_db, AsyncSessionLocal
from app.jurisdictions.service import get_jurisdiction
from app.scraping.models import ScrapeJob, ScrapeLog
from app.scraping.schemas import ScrapeJobResponse, ScrapeLogResponse, ScrapeRunRequest
from app.scraping import service as scrape_service
from app.scraping.source_registry import get_scraper, AVAILABLE_SOURCES

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/scraping", tags=["scraping"])


@router.post("/run", response_model=ScrapeJobResponse, status_code=status.HTTP_201_CREATED)
async def run_scrape(
    body: ScrapeRunRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> ScrapeJobResponse:
    j = await get_jurisdiction(db, body.jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=404, detail="Jurisdiction not found")

    scraper = get_scraper(body.source)
    if scraper is None:
        raise HTTPException(status_code=400, detail=f"Unknown source: {body.source}")

    job = await scrape_service.create_job(db, body.jurisdiction_id, body.source)

    async def _background_scrape():
        async with AsyncSessionLocal() as bg_db:
            bg_job = await scrape_service.get_job(bg_db, job.id)
            if bg_job:
                await scrape_service.run_scrape(
                    bg_db, bg_job, scraper, str(body.jurisdiction_id), body.max_documents
                )

    asyncio.create_task(_background_scrape())
    return job


@router.get("/jobs", response_model=list[ScrapeJobResponse])
async def list_jobs(
    jurisdiction_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> list[ScrapeJobResponse]:
    jobs = await scrape_service.list_jobs(db, jurisdiction_id)
    return jobs


@router.get("/jobs/{job_id}", response_model=ScrapeJobResponse)
async def get_job(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> ScrapeJobResponse:
    job = await scrape_service.get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/jobs/{job_id}/logs", response_model=list[ScrapeLogResponse])
async def get_job_logs(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> list[ScrapeLogResponse]:
    job = await scrape_service.get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    result = await db.execute(
        select(ScrapeLog).where(ScrapeLog.job_id == job_id).order_by(ScrapeLog.created_at)
    )
    return list(result.scalars().all())


@router.get("/sources")
async def list_sources(
    _: User = Depends(get_admin_user),
) -> list[str]:
    return AVAILABLE_SOURCES


# ── Schedule management ──────────────────────────────────────────────────────


class ScheduleCreateRequest(BaseModel):
    jurisdiction_id: uuid.UUID
    source: str
    interval_hours: Optional[int] = Field(None, description="Run every N hours")
    cron_expression: Optional[str] = Field(None, description="Cron expression (e.g., '0 2 * * 0')")
    max_documents: Optional[int] = None


@router.post("/schedule", status_code=status.HTTP_201_CREATED)
async def create_schedule(
    body: ScheduleCreateRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> dict:
    from app.scraping.scheduler import scheduler

    j = await get_jurisdiction(db, body.jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=404, detail="Jurisdiction not found")

    if body.source not in AVAILABLE_SOURCES:
        raise HTTPException(status_code=400, detail=f"Unknown source: {body.source}")

    schedule_id = str(uuid.uuid4())

    if body.cron_expression:
        scheduler.add_cron_schedule(
            schedule_id, str(body.jurisdiction_id), body.source,
            body.cron_expression, body.max_documents,
        )
    elif body.interval_hours:
        scheduler.add_interval_schedule(
            schedule_id, str(body.jurisdiction_id), body.source,
            body.interval_hours, body.max_documents,
        )
    else:
        raise HTTPException(
            status_code=400, detail="Provide either interval_hours or cron_expression"
        )

    return {"schedule_id": schedule_id, "status": "created"}


@router.get("/schedules")
async def list_schedules(
    _: User = Depends(get_admin_user),
) -> list[dict]:
    from app.scraping.scheduler import scheduler
    return scheduler.list_schedules()


@router.delete("/schedule/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_schedule(
    schedule_id: str,
    _: User = Depends(get_admin_user),
) -> None:
    from app.scraping.scheduler import scheduler
    if not scheduler.remove_schedule(schedule_id):
        raise HTTPException(status_code=404, detail="Schedule not found")
