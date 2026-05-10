"""French legal text scraper using the Legifrance open API (DILA/PISTE).

Source: https://api.aife.economie.gouv.fr (PISTE platform)
Covers: French codes (Code civil, Code pénal, etc.) and court decisions.

Requires LEGIFRANCE_CLIENT_ID and LEGIFRANCE_CLIENT_SECRET env vars.
Registration: https://piste.gouv.fr/
"""

from __future__ import annotations

import logging
import os
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_TOKEN_URL = "https://oauth.piste.gouv.fr/api/oauth/token"
_API_BASE = "https://api.piste.gouv.fr/dila/legifrance/lf-engine-app"

_MAJOR_CODES = [
    ("LEGITEXT000006070721", "Code civil"),
    ("LEGITEXT000006070719", "Code pénal"),
    ("LEGITEXT000006072050", "Code du travail"),
    ("LEGITEXT000006070933", "Code de commerce"),
    ("LEGITEXT000006069577", "Code général des impôts"),
    ("LEGITEXT000006074069", "Code de procédure pénale"),
    ("LEGITEXT000006070716", "Code de procédure civile"),
    ("LEGITEXT000006073984", "Code de la santé publique"),
    ("LEGITEXT000006074228", "Code de l'environnement"),
    ("LEGITEXT000006070158", "Code de l'urbanisme"),
]


class FranceScraper(BaseScraper):
    """Scrapes French legal codes from the Legifrance API."""

    def __init__(self) -> None:
        super().__init__(region=Region.FRANCE, request_delay=1.0)
        self._client_id = os.getenv("LEGIFRANCE_CLIENT_ID", "")
        self._client_secret = os.getenv("LEGIFRANCE_CLIENT_SECRET", "")
        self._normalizer = TextNormalizer()
        self._access_token: str = ""

    async def _authenticate(self) -> bool:
        if not self._client_id or not self._client_secret:
            logger.error("LEGIFRANCE_CLIENT_ID/SECRET not set")
            return False
        try:
            resp = await self._rate_limited_post(
                _TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "scope": "openid",
                },
            )
            data = resp.json()
            self._access_token = data.get("access_token", "")
            return bool(self._access_token)
        except Exception as e:
            logger.error("Legifrance auth failed: %s", e)
            return False

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        if not await self._authenticate():
            logger.warning("Skipping France scraper — authentication failed")
            return

        total = 0
        headers = {"Authorization": f"Bearer {self._access_token}"}

        for code_id, code_name in _MAJOR_CODES:
            try:
                resp = await self._rate_limited_post(
                    f"{_API_BASE}/consult/code/tableMatieres",
                    json={"textId": code_id, "date": None},
                    headers=headers,
                )
                toc_data = resp.json()
            except Exception as e:
                logger.warning("Failed to fetch TOC for %s: %s", code_name, e)
                continue

            articles = self._extract_articles(toc_data)

            for article_id, article_title in articles:
                try:
                    resp = await self._rate_limited_post(
                        f"{_API_BASE}/consult/getArticle",
                        json={"id": article_id},
                        headers=headers,
                    )
                    article_data = resp.json()
                    article = article_data.get("article", {})
                    html_content = article.get("texteHtml", "") or article.get("texte", "")

                    if not html_content:
                        continue

                    text = self._normalizer.normalize_html(html_content)
                    if not text.strip():
                        continue

                    yield ScrapeResult(
                        title=f"{code_name} — {article_title}",
                        text=text,
                        content_type=ContentType.STATUTE,
                        source_url=f"https://www.legifrance.gouv.fr/codes/article_lc/{article_id}",
                        language="fr",
                        region=Region.FRANCE,
                        metadata={"code_id": code_id, "article_id": article_id},
                    )
                    total += 1

                except Exception as e:
                    logger.debug("Failed to fetch article %s: %s", article_id, e)
                    continue

            logger.info("France: scraped %s — running total %d articles", code_name, total)

        logger.info("France: completed with %d articles", total)

    def _extract_articles(self, toc: dict) -> list[tuple[str, str]]:
        """Recursively extract (article_id, title) from TOC tree."""
        articles: list[tuple[str, str]] = []
        self._walk_toc(toc, articles)
        return articles

    def _walk_toc(self, node: dict, out: list[tuple[str, str]]) -> None:
        if isinstance(node, dict):
            if node.get("type") == "ARTICLE" or "article" in node.get("nature", "").lower():
                aid = node.get("id", "")
                title = node.get("titre", "") or node.get("num", "") or aid
                if aid:
                    out.append((aid, title))

            for child in node.get("articles", []):
                self._walk_toc(child, out)
            for child in node.get("sections", []):
                self._walk_toc(child, out)
            for child in node.get("children", []):
                self._walk_toc(child, out)

        elif isinstance(node, list):
            for item in node:
                self._walk_toc(item, out)
