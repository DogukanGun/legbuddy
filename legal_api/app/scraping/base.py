"""Base scraper ABC and shared data types for the legal scraping pipeline."""

from __future__ import annotations

import asyncio
import hashlib
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import AsyncIterator, Dict, Optional

import httpx

logger = logging.getLogger(__name__)


class ContentType(str, Enum):
    STATUTE = "statute"
    COURT_DECISION = "court_decision"
    REGULATION = "regulation"


class Region(str, Enum):
    GERMANY = "DE"
    EU = "EU"
    TURKEY = "TR"
    USA = "US"
    FRANCE = "FR"
    ITALY = "IT"
    SPAIN = "ES"
    NETHERLANDS = "NL"


@dataclass
class ScrapeResult:
    title: str
    text: str
    content_type: ContentType
    source_url: str
    language: str
    region: Region
    metadata: Dict[str, str] = field(default_factory=dict)

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

    @property
    def filename(self) -> str:
        safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in self.title)
        return f"{self.region.value}_{safe_title[:80]}".strip()


class BaseScraper(ABC):
    """Abstract base for all legal data scrapers.

    Subclasses implement `scrape()` which yields `ScrapeResult` objects one at a
    time. The base class provides rate-limiting and a shared HTTP client.
    """

    def __init__(
        self,
        region: Region,
        request_delay: float = 1.0,
        timeout: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        self.region = region
        self._request_delay = request_delay
        self._timeout = timeout
        self._max_retries = max_retries
        self._last_request_time: float = 0.0
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=True,
                headers={"User-Agent": "LegBuddy/1.0 (legal-research-bot)"},
            )
        return self._client

    async def _rate_limited_get(self, url: str, **kwargs) -> httpx.Response:
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < self._request_delay:
            await asyncio.sleep(self._request_delay - elapsed)

        client = await self._get_client()
        last_exc: Optional[Exception] = None

        for attempt in range(1, self._max_retries + 1):
            try:
                self._last_request_time = time.monotonic()
                resp = client.get(url, **kwargs)
                if not isinstance(resp, httpx.Response):
                    resp = await resp
                resp.raise_for_status()
                return resp
            except httpx.HTTPStatusError as exc:
                if exc.response.status_code == 429:
                    wait = min(2 ** attempt, 30)
                    logger.warning("Rate-limited on %s, waiting %ds", url, wait)
                    await asyncio.sleep(wait)
                    last_exc = exc
                    continue
                raise
            except (httpx.ConnectError, httpx.ReadTimeout) as exc:
                wait = 2 ** attempt
                logger.warning("Connection issue on %s (attempt %d): %s", url, attempt, exc)
                await asyncio.sleep(wait)
                last_exc = exc

        raise RuntimeError(f"Failed after {self._max_retries} retries: {last_exc}")

    async def _rate_limited_post(self, url: str, **kwargs) -> httpx.Response:
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < self._request_delay:
            await asyncio.sleep(self._request_delay - elapsed)

        client = await self._get_client()
        self._last_request_time = time.monotonic()
        resp = await client.post(url, **kwargs)
        resp.raise_for_status()
        return resp

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    @abstractmethod
    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        """Yield scraped legal documents one at a time."""
        ...  # pragma: no cover
        # Must be an async generator in subclasses
        yield  # type: ignore[misc]
