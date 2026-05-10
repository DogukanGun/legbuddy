"""EUR-Lex scraper using the CELLAR SPARQL endpoint and REST API.

Covers EU directives, regulations, and CJEU (Court of Justice) decisions.
SPARQL endpoint: https://publications.europa.eu/webapi/rdf/sparql
Content retrieval via Publications Office REST API.
"""

from __future__ import annotations

import logging
from typing import AsyncIterator
from urllib.parse import quote_plus

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_SPARQL_ENDPOINT = "https://publications.europa.eu/webapi/rdf/sparql"
_CELLAR_BASE = "https://publications.europa.eu/resource/cellar/"

_SPARQL_LEGISLATION = """
PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT DISTINCT ?work ?title ?celex ?date ?type WHERE {{
  ?work a cdm:legislation_secondary .
  ?work cdm:resource_legal_eli ?eli .
  ?work cdm:work_has_resource-type ?type .
  ?work cdm:work_date_document ?date .
  OPTIONAL {{ ?work cdm:work_has_expression ?expr .
              ?expr cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> .
              ?expr cdm:expression_title ?title . }}
  OPTIONAL {{ ?work cdm:resource_legal_id_celex ?celex . }}
  FILTER(?type IN (
    <http://publications.europa.eu/resource/authority/resource-type/REG>,
    <http://publications.europa.eu/resource/authority/resource-type/DIR>,
    <http://publications.europa.eu/resource/authority/resource-type/DEC>
  ))
}}
ORDER BY DESC(?date)
LIMIT {limit}
OFFSET {offset}
"""

_SPARQL_CJEU = """
PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>

SELECT DISTINCT ?work ?title ?celex ?date WHERE {{
  ?work a cdm:case-law .
  ?work cdm:work_date_document ?date .
  OPTIONAL {{ ?work cdm:work_has_expression ?expr .
              ?expr cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> .
              ?expr cdm:expression_title ?title . }}
  OPTIONAL {{ ?work cdm:resource_legal_id_celex ?celex . }}
}}
ORDER BY DESC(?date)
LIMIT {limit}
OFFSET {offset}
"""


class EULexScraper(BaseScraper):
    """Scrapes EU legislation and CJEU decisions from EUR-Lex via CELLAR."""

    def __init__(self, page_size: int = 50) -> None:
        super().__init__(region=Region.EU, request_delay=1.5)
        self._page_size = page_size
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        async for result in self._scrape_legislation():
            yield result
        async for result in self._scrape_cjeu():
            yield result

    async def _run_sparql(self, query: str) -> list[dict]:
        try:
            resp = await self._rate_limited_get(
                _SPARQL_ENDPOINT,
                params={"query": query},
                headers={"Accept": "application/sparql-results+json"},
            )
            data = resp.json()
            return data.get("results", {}).get("bindings", [])
        except Exception as e:
            logger.error("SPARQL query failed: %s", e)
            return []

    async def _fetch_content(self, cellar_uri: str) -> str:
        """Fetch HTML content for a CELLAR resource."""
        try:
            resp = await self._rate_limited_get(
                cellar_uri,
                headers={
                    "Accept": "text/html, application/xhtml+xml",
                    "Accept-Language": "eng",
                },
            )
            return self._normalizer.normalize_html(resp.text)
        except Exception:
            pass

        try:
            resp = await self._rate_limited_get(
                cellar_uri,
                headers={"Accept": "application/xml, text/xml"},
            )
            return self._normalizer.normalize_xml(resp.text)
        except Exception as e:
            logger.debug("Could not fetch content for %s: %s", cellar_uri, e)
            return ""

    async def _scrape_legislation(self) -> AsyncIterator[ScrapeResult]:
        offset = 0
        total = 0

        while True:
            query = _SPARQL_LEGISLATION.format(limit=self._page_size, offset=offset)
            bindings = await self._run_sparql(query)
            if not bindings:
                break

            for b in bindings:
                work_uri = b.get("work", {}).get("value", "")
                title = b.get("title", {}).get("value", "")
                celex = b.get("celex", {}).get("value", "")
                res_type = b.get("type", {}).get("value", "")

                if not work_uri:
                    continue

                text = await self._fetch_content(work_uri)
                if not text.strip():
                    continue

                content_type = ContentType.REGULATION
                if "DIR" in res_type:
                    content_type = ContentType.STATUTE
                elif "DEC" in res_type:
                    content_type = ContentType.REGULATION

                eurlex_url = f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{celex}" if celex else work_uri

                yield ScrapeResult(
                    title=title or celex or f"EU Legislation {total}",
                    text=text,
                    content_type=content_type,
                    source_url=eurlex_url,
                    language="en",
                    region=Region.EU,
                    metadata={"celex": celex, "work_uri": work_uri},
                )
                total += 1

                if total % 25 == 0:
                    logger.info("EUR-Lex legislation: scraped %d documents", total)

            offset += self._page_size

        logger.info("EUR-Lex legislation: completed with %d documents", total)

    async def _scrape_cjeu(self) -> AsyncIterator[ScrapeResult]:
        offset = 0
        total = 0

        while True:
            query = _SPARQL_CJEU.format(limit=self._page_size, offset=offset)
            bindings = await self._run_sparql(query)
            if not bindings:
                break

            for b in bindings:
                work_uri = b.get("work", {}).get("value", "")
                title = b.get("title", {}).get("value", "")
                celex = b.get("celex", {}).get("value", "")

                if not work_uri:
                    continue

                text = await self._fetch_content(work_uri)
                if not text.strip():
                    continue

                eurlex_url = f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{celex}" if celex else work_uri

                yield ScrapeResult(
                    title=title or celex or f"CJEU Decision {total}",
                    text=text,
                    content_type=ContentType.COURT_DECISION,
                    source_url=eurlex_url,
                    language="en",
                    region=Region.EU,
                    metadata={"celex": celex, "work_uri": work_uri},
                )
                total += 1

                if total % 25 == 0:
                    logger.info("EUR-Lex CJEU: scraped %d decisions", total)

            offset += self._page_size

        logger.info("EUR-Lex CJEU: completed with %d decisions", total)
