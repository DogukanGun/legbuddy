"""Scrape scheduler: recurring background scrapes using APScheduler."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.database import AsyncSessionLocal
from app.scraping import service as scrape_service
from app.scraping.source_registry import get_scraper

logger = logging.getLogger(__name__)


class ScrapeScheduler:
    """Manages recurring scrape schedules backed by APScheduler."""

    def __init__(self) -> None:
        self._scheduler = AsyncIOScheduler()
        self._schedules: dict[str, dict] = {}

    def start(self) -> None:
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info("ScrapeScheduler started")

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("ScrapeScheduler shut down")

    def add_interval_schedule(
        self,
        schedule_id: str,
        jurisdiction_id: str,
        source: str,
        hours: int = 24,
        max_documents: int | None = None,
    ) -> str:
        """Schedule a scrape to run at a fixed interval."""
        if schedule_id in self._schedules:
            self.remove_schedule(schedule_id)

        self._scheduler.add_job(
            _run_scheduled_scrape,
            trigger=IntervalTrigger(hours=hours),
            args=[jurisdiction_id, source, max_documents],
            id=schedule_id,
            replace_existing=True,
        )

        self._schedules[schedule_id] = {
            "jurisdiction_id": jurisdiction_id,
            "source": source,
            "interval_hours": hours,
            "max_documents": max_documents,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        logger.info(
            "Added interval schedule %s: %s every %dh for jurisdiction %s",
            schedule_id, source, hours, jurisdiction_id,
        )
        return schedule_id

    def add_cron_schedule(
        self,
        schedule_id: str,
        jurisdiction_id: str,
        source: str,
        cron_expression: str,
        max_documents: int | None = None,
    ) -> str:
        """Schedule a scrape using a cron expression (e.g., '0 2 * * 0' for weekly Sunday 2AM)."""
        if schedule_id in self._schedules:
            self.remove_schedule(schedule_id)

        parts = cron_expression.split()
        trigger = CronTrigger(
            minute=parts[0] if len(parts) > 0 else "0",
            hour=parts[1] if len(parts) > 1 else "0",
            day=parts[2] if len(parts) > 2 else "*",
            month=parts[3] if len(parts) > 3 else "*",
            day_of_week=parts[4] if len(parts) > 4 else "*",
        )

        self._scheduler.add_job(
            _run_scheduled_scrape,
            trigger=trigger,
            args=[jurisdiction_id, source, max_documents],
            id=schedule_id,
            replace_existing=True,
        )

        self._schedules[schedule_id] = {
            "jurisdiction_id": jurisdiction_id,
            "source": source,
            "cron": cron_expression,
            "max_documents": max_documents,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        logger.info(
            "Added cron schedule %s: %s [%s] for jurisdiction %s",
            schedule_id, source, cron_expression, jurisdiction_id,
        )
        return schedule_id

    def remove_schedule(self, schedule_id: str) -> bool:
        if schedule_id in self._schedules:
            try:
                self._scheduler.remove_job(schedule_id)
            except Exception:
                pass
            del self._schedules[schedule_id]
            logger.info("Removed schedule %s", schedule_id)
            return True
        return False

    def list_schedules(self) -> list[dict]:
        return [{"id": k, **v} for k, v in self._schedules.items()]


async def _run_scheduled_scrape(
    jurisdiction_id: str,
    source: str,
    max_documents: int | None,
) -> None:
    """Callback executed by APScheduler for each scheduled scrape."""
    logger.info("Scheduled scrape starting: %s for %s", source, jurisdiction_id)

    scraper = get_scraper(source)
    if scraper is None:
        logger.error("Unknown source in schedule: %s", source)
        return

    async with AsyncSessionLocal() as db:
        job = await scrape_service.create_job(
            db, uuid.UUID(jurisdiction_id), source
        )
        await scrape_service.run_scrape(
            db, job, scraper, jurisdiction_id, max_documents
        )

    logger.info(
        "Scheduled scrape finished: %s for %s — %d found, %d ingested",
        source, jurisdiction_id, job.documents_found, job.documents_ingested,
    )


# Singleton instance
scheduler = ScrapeScheduler()
