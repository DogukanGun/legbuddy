"""Registry mapping source identifiers to scraper instances."""

from __future__ import annotations

from typing import Optional

from app.scraping.base import BaseScraper


def get_scraper(source: str, max_docs: int | None = None) -> Optional[BaseScraper]:
    """Return a fresh scraper instance for the given source identifier."""
    if source == "germany_statutes":
        from app.scraping.sources.germany import GermanyStatuteScraper
        return GermanyStatuteScraper()
    elif source == "germany_curated":
        from app.scraping.sources.germany import GermanyCuratedStatuteScraper
        return GermanyCuratedStatuteScraper()
    elif source == "germany_court":
        from app.scraping.sources.germany import GermanyCourtScraper
        return GermanyCourtScraper(max_judgements=max_docs)
    elif source == "eurlex":
        from app.scraping.sources.eurlex import EULexScraper
        return EULexScraper()
    elif source == "usa_govinfo":
        from app.scraping.sources.usa import GovInfoScraper
        return GovInfoScraper()
    elif source == "usa_courtlistener":
        from app.scraping.sources.usa import CourtListenerScraper
        return CourtListenerScraper()
    elif source == "france":
        from app.scraping.sources.france import FranceScraper
        return FranceScraper()
    elif source == "italy":
        from app.scraping.sources.italy import ItalyScraper
        return ItalyScraper()
    elif source == "spain":
        from app.scraping.sources.spain import SpainScraper
        return SpainScraper()
    elif source == "netherlands":
        from app.scraping.sources.netherlands import NetherlandsScraper
        return NetherlandsScraper()
    return None


AVAILABLE_SOURCES = [
    "germany_statutes",
    "germany_curated",
    "germany_court",
    "eurlex",
    "usa_govinfo",
    "usa_courtlistener",
    "france",
    "italy",
    "spain",
    "netherlands",
]
