"""Turkish legal text scrapers.

Sources:
- mevzuat.gov.tr — legislation (laws, KHK, regulations, presidential decrees)
- karararama.yargitay.gov.tr — Court of Cassation decisions
- danistay.gov.tr — Council of State decisions
"""

from __future__ import annotations

import logging
import re
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_MEVZUAT_BASE = "https://www.mevzuat.gov.tr"
_MEVZUAT_SEARCH = f"{_MEVZUAT_BASE}/mevzuat"
_CONNECT_TIMEOUT = 10.0
_YARGITAY_BASE = "https://karararama.yargitay.gov.tr"
_DANISTAY_BASE = "https://www.danistay.gov.tr"

_LEGISLATION_TYPES = [
    ("kanun", "Kanun", ContentType.STATUTE),
    ("kanunhukkundekararname", "KHK", ContentType.STATUTE),
    ("cumhurbaskanligikararnamesi", "Cumhurbaşkanlığı Kararnamesi", ContentType.REGULATION),
    ("tuzuk", "Tüzük", ContentType.REGULATION),
    ("yonetmelik", "Yönetmelik", ContentType.REGULATION),
]

_MAJOR_TURKISH_LAWS = [
    ("5237", "Türk Ceza Kanunu"),
    ("6098", "Türk Borçlar Kanunu"),
    ("6102", "Türk Ticaret Kanunu"),
    ("4721", "Türk Medeni Kanunu"),
    ("6100", "Hukuk Muhakemeleri Kanunu"),
    ("5271", "Ceza Muhakemesi Kanunu"),
    ("2709", "Türkiye Cumhuriyeti Anayasası"),
    ("4857", "İş Kanunu"),
    ("6502", "Tüketicinin Korunması Hakkında Kanun"),
    ("6698", "Kişisel Verilerin Korunması Kanunu"),
    ("5651", "İnternet Ortamında Yapılan Yayınların Düzenlenmesi"),
    ("213", "Vergi Usul Kanunu"),
    ("193", "Gelir Vergisi Kanunu"),
    ("5520", "Kurumlar Vergisi Kanunu"),
    ("2577", "İdari Yargılama Usulü Kanunu"),
    ("2886", "Devlet İhale Kanunu"),
    ("4734", "Kamu İhale Kanunu"),
    ("657", "Devlet Memurları Kanunu"),
    ("5510", "Sosyal Sigortalar ve Genel Sağlık Sigortası Kanunu"),
    ("3065", "Katma Değer Vergisi Kanunu"),
]


class TurkeyLegislationScraper(BaseScraper):
    """Scrapes Turkish legislation from mevzuat.gov.tr."""

    def __init__(self) -> None:
        super().__init__(region=Region.TURKEY, request_delay=2.0)
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        total = 0

        for law_number, law_title in _MAJOR_TURKISH_LAWS:
            try:
                url = f"{_MEVZUAT_BASE}/mevzuatmetin/{law_number}.htm"
                resp = await self._rate_limited_get(url)
                html = resp.text
            except Exception:
                try:
                    url = f"{_MEVZUAT_BASE}/MevzuatMetin/{law_number}.htm"
                    resp = await self._rate_limited_get(url)
                    html = resp.text
                except Exception as e:
                    logger.warning("Turkey: failed to fetch law %s (%s): %s", law_number, law_title, e)
                    continue

            text = self._normalizer.normalize_html(html)
            if not text.strip() or len(text) < 200:
                logger.debug("Turkey: empty content for %s", law_title)
                continue

            yield ScrapeResult(
                title=law_title,
                text=text,
                content_type=ContentType.STATUTE,
                source_url=url,
                language="tr",
                region=Region.TURKEY,
                metadata={"law_number": law_number},
            )
            total += 1
            logger.info("Turkey legislation: scraped %s (law %s)", law_title, law_number)

        async for result in self._scrape_by_type():
            yield result
            total += 1

        logger.info("Turkey legislation: completed with %d documents", total)

    async def _scrape_by_type(self) -> AsyncIterator[ScrapeResult]:
        """Scrape legislation indices by type from mevzuat.gov.tr."""
        for type_slug, type_name, content_type in _LEGISLATION_TYPES:
            try:
                url = f"{_MEVZUAT_BASE}/{type_slug}"
                resp = await self._rate_limited_get(url)
                html = resp.text
            except Exception as e:
                logger.debug("Turkey: failed to fetch %s index: %s", type_name, e)
                continue

            links = re.findall(
                r'href=["\'](?:/MevzuatMetin/|/mevzuatmetin/)(\d+\.htm)["\']',
                html,
                re.IGNORECASE,
            )

            for link in links[:50]:
                law_num = link.replace(".htm", "")
                detail_url = f"{_MEVZUAT_BASE}/mevzuatmetin/{link}"
                try:
                    resp = await self._rate_limited_get(detail_url)
                    text = self._normalizer.normalize_html(resp.text)

                    if not text.strip() or len(text) < 200:
                        continue

                    title_match = re.search(r"<title>(.*?)</title>", resp.text, re.IGNORECASE | re.DOTALL)
                    title = title_match.group(1).strip() if title_match else f"{type_name} {law_num}"

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=content_type,
                        source_url=detail_url,
                        language="tr",
                        region=Region.TURKEY,
                        metadata={"law_number": law_num, "type": type_slug},
                    )

                except Exception as e:
                    logger.debug("Turkey: failed to fetch %s: %s", detail_url, e)
                    continue


class TurkeyCourtScraper(BaseScraper):
    """Scrapes Turkish court decisions from Yargitay and Danistay."""

    def __init__(self) -> None:
        super().__init__(region=Region.TURKEY, request_delay=3.0)
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        total = 0

        async for result in self._scrape_yargitay():
            yield result
            total += 1

        async for result in self._scrape_danistay():
            yield result
            total += 1

        logger.info("Turkey court decisions: completed with %d", total)

    async def _scrape_yargitay(self) -> AsyncIterator[ScrapeResult]:
        """Scrape Court of Cassation decisions."""
        scraped = 0

        try:
            search_url = f"{_YARGITAY_BASE}/arama"
            resp = await self._rate_limited_get(search_url)
            html = resp.text

            decision_links = re.findall(
                r'href=["\']([^"\']*(?:karar|detay)[^"\']*)["\']',
                html,
                re.IGNORECASE,
            )

            for link in decision_links[:100]:
                if not link.startswith("http"):
                    link = f"{_YARGITAY_BASE}/{link.lstrip('/')}"

                try:
                    resp = await self._rate_limited_get(link)
                    text = self._normalizer.normalize_html(resp.text)

                    if not text.strip() or len(text) < 200:
                        continue

                    title_match = re.search(r"<title>(.*?)</title>", resp.text, re.IGNORECASE | re.DOTALL)
                    title = title_match.group(1).strip() if title_match else f"Yargıtay Kararı {scraped}"

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=ContentType.COURT_DECISION,
                        source_url=link,
                        language="tr",
                        region=Region.TURKEY,
                        metadata={"court": "yargitay"},
                    )
                    scraped += 1

                except Exception as e:
                    logger.debug("Yargitay: failed to fetch decision: %s", e)
                    continue

        except Exception as e:
            logger.warning("Yargitay search failed: %s", e)

        logger.info("Yargitay: scraped %d decisions", scraped)

    async def _scrape_danistay(self) -> AsyncIterator[ScrapeResult]:
        """Scrape Council of State decisions."""
        scraped = 0

        try:
            url = f"{_DANISTAY_BASE}/kararlar"
            resp = await self._rate_limited_get(url)
            html = resp.text

            decision_links = re.findall(
                r'href=["\']([^"\']*(?:karar|detay)[^"\']*)["\']',
                html,
                re.IGNORECASE,
            )

            for link in decision_links[:100]:
                if not link.startswith("http"):
                    link = f"{_DANISTAY_BASE}/{link.lstrip('/')}"

                try:
                    resp = await self._rate_limited_get(link)
                    text = self._normalizer.normalize_html(resp.text)

                    if not text.strip() or len(text) < 200:
                        continue

                    title_match = re.search(r"<title>(.*?)</title>", resp.text, re.IGNORECASE | re.DOTALL)
                    title = title_match.group(1).strip() if title_match else f"Danıştay Kararı {scraped}"

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=ContentType.COURT_DECISION,
                        source_url=link,
                        language="tr",
                        region=Region.TURKEY,
                        metadata={"court": "danistay"},
                    )
                    scraped += 1

                except Exception as e:
                    logger.debug("Danistay: failed to fetch decision: %s", e)
                    continue

        except Exception as e:
            logger.warning("Danistay search failed: %s", e)

        logger.info("Danistay: scraped %d decisions", scraped)
