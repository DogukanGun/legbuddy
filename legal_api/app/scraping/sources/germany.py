"""German legal text scrapers using the germanlegaltexts package.

Sources:
- gesetze-im-internet.de for federal statutes (Gesetzbücher)
- rechtsprechung-im-internet.de for court decisions (Rechtsprechung)
"""

from __future__ import annotations

import logging
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult

logger = logging.getLogger(__name__)

_BASE_URL_LAWS = "https://www.gesetze-im-internet.de"
_BASE_URL_COURT = "https://www.rechtsprechung-im-internet.de"


class GermanyStatuteScraper(BaseScraper):
    """Scrapes all German federal statutes from gesetze-im-internet.de."""

    def __init__(self, max_per_second: float = 2.0) -> None:
        super().__init__(region=Region.GERMANY, request_delay=1.0 / max_per_second)
        self._max_per_second = max_per_second

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        from germanlegaltexts.GermanLawDownloader import GermanLawDownloader

        downloader = GermanLawDownloader()
        count = 0

        async for book in downloader.iter_all_law_books(max_per_second=self._max_per_second):
            try:
                abbreviation = ""
                full_title = ""
                paragraphs_text: list[str] = []

                if book.norms:
                    meta = book.norms[0].metadaten
                    abbreviation = getattr(meta, "jurabk", "") or ""
                    full_title = getattr(meta, "langue", "") or abbreviation

                for norm in book.norms:
                    meta = norm.metadaten
                    para_title = getattr(meta, "titel", "") or ""
                    enbez = getattr(meta, "enbez", "") or ""

                    text_content = ""
                    if norm.textdaten and norm.textdaten.text and norm.textdaten.text.content:
                        text_content = norm.textdaten.text.content.text or ""

                    if text_content.strip():
                        header = enbez if enbez else para_title
                        if header:
                            paragraphs_text.append(f"{header}\n{text_content}")
                        else:
                            paragraphs_text.append(text_content)

                full_text = "\n\n".join(paragraphs_text)
                if not full_text.strip():
                    continue

                title = full_title or abbreviation or f"German Law {count}"
                source_url = f"{_BASE_URL_LAWS}/{abbreviation.lower()}/" if abbreviation else _BASE_URL_LAWS

                yield ScrapeResult(
                    title=title,
                    text=full_text,
                    content_type=ContentType.STATUTE,
                    source_url=source_url,
                    language="de",
                    region=Region.GERMANY,
                    metadata={"abbreviation": abbreviation},
                )
                count += 1
                if count % 50 == 0:
                    logger.info("Germany statutes: scraped %d law books", count)

            except Exception as e:
                logger.error("Failed to parse German law book: %s", e)
                continue

        logger.info("Germany statutes: completed with %d law books", count)


class GermanyCourtScraper(BaseScraper):
    """Scrapes German court decisions from rechtsprechung-im-internet.de."""

    def __init__(self, max_per_second: float = 2.0, max_judgements: int | None = None) -> None:
        super().__init__(region=Region.GERMANY, request_delay=1.0 / max_per_second)
        self._max_per_second = max_per_second
        self._max_judgements = max_judgements

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        import httpx as _httpx
        from germanlegaltexts.GermanJudgementDownloader import GermanJudgementDownloader

        downloader = GermanJudgementDownloader()
        count = 0

        async with _httpx.AsyncClient(
            timeout=_httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0)
        ) as client:
            items = await downloader._get_all_judgement_index_items_async(client)
            if self._max_judgements:
                items = items[:self._max_judgements]
            gen = downloader._iter_judgements(client, items, self._max_per_second)

            async for judgement in gen:
                try:
                    case_number = getattr(judgement, "aktenzeichen", "") or ""
                    court_type = getattr(judgement, "gertyp", "") or ""
                    doc_type = getattr(judgement, "doktyp", "") or ""

                    text_parts: list[str] = []

                    for attr in ("tatbestand", "gruende", "entscheidungsgruende", "tenor"):
                        content = getattr(judgement, attr, None)
                        if content and hasattr(content, "text") and content.text:
                            text_parts.append(content.text)
                        elif isinstance(content, str) and content.strip():
                            text_parts.append(content)

                    full_text = "\n\n".join(text_parts)
                    if not full_text.strip():
                        continue

                    title = f"{court_type} — {case_number}" if court_type and case_number else case_number or f"Judgement {count}"

                    yield ScrapeResult(
                        title=title,
                        text=full_text,
                        content_type=ContentType.COURT_DECISION,
                        source_url=_BASE_URL_COURT,
                        language="de",
                        region=Region.GERMANY,
                        metadata={
                            "case_number": case_number,
                            "court_type": court_type,
                            "document_type": doc_type,
                        },
                    )
                    count += 1
                    if count % 100 == 0:
                        logger.info("Germany court decisions: scraped %d", count)

                except Exception as e:
                    logger.error("Failed to parse German judgement: %s", e)
                    continue

        logger.info("Germany court decisions: completed with %d decisions", count)
