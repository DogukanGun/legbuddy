"""HTML/XML to clean plaintext normalizer.

Preserves article structure markers (Article, §, Madde, Section, etc.) that the
ArticleChunker relies on for structured chunking.
"""

from __future__ import annotations

import re
import unicodedata

from bs4 import BeautifulSoup, NavigableString, Tag


_MULTI_NEWLINE = re.compile(r"\n{3,}")
_MULTI_SPACE = re.compile(r"[^\S\n]{2,}")
_BOILERPLATE_PATTERNS = [
    re.compile(r"(?i)cookie\s*(policy|consent|notice).*?\n"),
    re.compile(r"(?i)privacy\s*policy.*?\n"),
    re.compile(r"(?i)terms\s*of\s*(use|service).*?\n"),
    re.compile(r"(?i)all\s*rights\s*reserved.*?\n"),
    re.compile(r"(?i)©\s*\d{4}.*?\n"),
]

_BLOCK_TAGS = {
    "p", "div", "h1", "h2", "h3", "h4", "h5", "h6",
    "li", "tr", "br", "hr", "blockquote", "pre", "article", "section",
}


class TextNormalizer:
    """Converts HTML/XML content to clean plaintext for the RAG pipeline."""

    def normalize_html(self, html: str) -> str:
        soup = BeautifulSoup(html, "lxml")

        for tag in soup.find_all(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = self._extract_with_structure(soup)
        return self._clean(text)

    def normalize_xml(self, xml: str) -> str:
        soup = BeautifulSoup(xml, "lxml-xml")
        text = soup.get_text(separator="\n")
        return self._clean(text)

    def normalize_plain(self, text: str) -> str:
        return self._clean(text)

    def _extract_with_structure(self, element: Tag) -> str:
        parts: list[str] = []
        for child in element.children:
            if isinstance(child, NavigableString):
                text = str(child).strip()
                if text:
                    parts.append(text)
            elif isinstance(child, Tag):
                inner = self._extract_with_structure(child)
                if child.name in _BLOCK_TAGS:
                    parts.append(f"\n{inner}\n")
                else:
                    parts.append(inner)
        return " ".join(parts)

    def _clean(self, text: str) -> str:
        text = unicodedata.normalize("NFKC", text)

        for pattern in _BOILERPLATE_PATTERNS:
            text = pattern.sub("", text)

        text = _MULTI_SPACE.sub(" ", text)
        text = _MULTI_NEWLINE.sub("\n\n", text)

        lines = [line.strip() for line in text.splitlines()]
        text = "\n".join(lines)

        return text.strip()
