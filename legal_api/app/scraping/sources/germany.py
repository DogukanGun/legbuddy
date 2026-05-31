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


CURATED_GERMAN_STATUTE_ABBREVS = [
    "gg",        # Grundgesetz (Basic Law)
    "bgb",       # Bürgerliches Gesetzbuch (Civil Code)
    "hgb",       # Handelsgesetzbuch (Commercial Code)
    "stgb",      # Strafgesetzbuch (Criminal Code)
    "arbzg",     # Arbeitszeitgesetz (Working Time Act)
    "burlg",     # Bundesurlaubsgesetz (Federal Vacation Act)
    "kschg",     # Kündigungsschutzgesetz (Protection Against Dismissal)
    "milog",     # Mindestlohngesetz (Minimum Wage Act)
    "tzbfg",     # Teilzeit- und Befristungsgesetz (Part-Time / Fixed-Term)
    "entgfg",    # Entgeltfortzahlungsgesetz (Continued Remuneration / Sick Pay)
    "muschg_2018", # Mutterschutzgesetz (Maternity Protection)
    "beeg",      # Bundeselterngeld- und Elternzeitgesetz (Parental Leave)
    "agg",       # Allgemeines Gleichbehandlungsgesetz (Equal Treatment)
    "betrvg",    # Betriebsverfassungsgesetz (Works Council Constitution)
    "sgb_4",     # SGB IV — social insurance basics (includes Werkstudent rules)
    "sgb_5",     # SGB V — statutory health insurance
    "estg",      # Einkommensteuergesetz (Income Tax)
    "ao_1977",   # Abgabenordnung (Fiscal Code)
    "bdsg_2018", # Bundesdatenschutzgesetz (Federal Data Protection)
    "nachwg",    # Nachweisgesetz (Verification of Employment Conditions)
]


class GermanyCuratedStatuteScraper(BaseScraper):
    """Fetches a hand-picked set of high-impact German federal statutes."""

    def __init__(self, abbrevs: list[str] | None = None, max_per_second: float = 1.0) -> None:
        super().__init__(region=Region.GERMANY, request_delay=1.0 / max_per_second)
        self._abbrevs = abbrevs or CURATED_GERMAN_STATUTE_ABBREVS

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        from germanlegaltexts.GermanLawDownloader import GermanLawDownloader

        downloader = GermanLawDownloader()
        for abbrev in self._abbrevs:
            url = f"{_BASE_URL_LAWS}/{abbrev}/xml.zip"
            try:
                book = downloader.download_law_book(url)
            except Exception as e:
                logger.error("Curated DE: failed to fetch %s (%s): %s", abbrev, url, e)
                continue

            try:
                if not book.norms:
                    logger.warning("Curated DE: %s returned no norms", abbrev)
                    continue

                meta0 = book.norms[0].metadaten
                abbreviation = getattr(meta0, "jurabk", "") or abbrev
                full_title = getattr(meta0, "langue", "") or abbreviation

                paragraphs_text: list[str] = []
                for norm in book.norms:
                    meta = norm.metadaten
                    para_title = getattr(meta, "titel", "") or ""
                    enbez = getattr(meta, "enbez", "") or ""
                    text_content = ""
                    if norm.textdaten and norm.textdaten.text and norm.textdaten.text.content:
                        text_content = norm.textdaten.text.content.text or ""
                    if text_content.strip():
                        header = enbez if enbez else para_title
                        paragraphs_text.append(f"{header}\n{text_content}" if header else text_content)

                full_text = "\n\n".join(paragraphs_text)
                if not full_text.strip():
                    logger.warning("Curated DE: %s had norms but no text", abbrev)
                    continue

                logger.info("Curated DE: yielding %s (%d norms, %d chars)", abbreviation, len(book.norms), len(full_text))
                yield ScrapeResult(
                    title=full_title,
                    text=full_text,
                    content_type=ContentType.STATUTE,
                    source_url=f"{_BASE_URL_LAWS}/{abbrev}/",
                    language="de",
                    region=Region.GERMANY,
                    metadata={"abbreviation": abbreviation},
                )

            except Exception as e:
                logger.error("Curated DE: failed to parse %s: %s", abbrev, e)
                continue

        logger.info("Curated DE: completed (%d abbrevs requested)", len(self._abbrevs))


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
