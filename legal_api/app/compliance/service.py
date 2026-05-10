"""Compliance check service: extract text, retrieve laws, analyse with LLM."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import List

from app.jurisdictions import registry
from app.rag.llm import prompts as P
from app.rag.models import Citation
from app.rag.retrieval.graph_retriever import AugmentedResult
from app.compliance.schemas import (
    ComplianceAnalysis,
    ComplianceFinding,
)

logger = logging.getLogger(__name__)

MAX_DOC_CHARS = 12_000


def extract_text_from_bytes(raw: bytes, filename: str) -> str:
    """Extract plaintext from PDF bytes or decode as UTF-8 for TXT."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return _extract_pdf(raw)
    return raw.decode("utf-8", errors="replace")


def _extract_pdf(pdf_bytes: bytes) -> str:
    import io
    try:
        import pdfplumber  # type: ignore
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        text = "\n".join(pages)
        if text.strip():
            return text
    except Exception as e:
        logger.warning("pdfplumber failed: %s — trying pypdf", e)

    from pypdf import PdfReader  # type: ignore
    reader = PdfReader(io.BytesIO(pdf_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


async def run_compliance_check(
    jurisdiction_id: str,
    document_text: str,
    question: str,
) -> tuple[ComplianceAnalysis, List[Citation]]:
    """Retrieve relevant laws and run LLM compliance analysis.

    Returns (analysis, citations).
    """
    pipeline = await registry.get_or_create(jurisdiction_id)

    if not pipeline._initialized:
        await pipeline.initialize()

    if not pipeline.chunk_store.all():
        return (
            ComplianceAnalysis(
                compliant=False,
                summary="No legal documents have been ingested for this jurisdiction.",
                findings=[],
            ),
            [],
        )

    doc_excerpt = document_text[:MAX_DOC_CHARS]
    search_query = f"{question}\n\n{doc_excerpt[:2000]}"

    assert pipeline.retriever is not None
    base_chunks = await pipeline.retriever.retrieve(search_query, top_k_final=15)

    assert pipeline.graph_retriever is not None
    aug: AugmentedResult = await asyncio.get_event_loop().run_in_executor(
        None, pipeline.graph_retriever.augment, search_query, base_chunks,
    )

    context, citations = pipeline._assemble_context(aug.augmented_chunks)
    graph_triplets_str = _format_triplets(aug.graph_triplets)

    system = P.COMPLIANCE_SYSTEM.format(
        context=context,
        graph_triplets=graph_triplets_str or "(none)",
    )
    user = P.COMPLIANCE_USER.format(
        question=question,
        document_text=doc_excerpt,
    )

    raw = await pipeline.llm.generate(system, user)
    analysis = _parse_analysis(raw)
    return analysis, citations


def _format_triplets(triplets: list) -> str:
    if not triplets:
        return ""
    lines = []
    for t in triplets[:15]:
        sem = t.get("sem_type", "")
        suffix = f" [{sem}]" if sem and sem != "general" else ""
        lines.append(f"• {t['node1']} —[{t['edge']}]→ {t['node2']}{suffix}")
    return "\n".join(lines)


def _parse_analysis(raw: str) -> ComplianceAnalysis:
    """Best-effort parse of the LLM JSON response."""
    cleaned = raw.strip()
    cleaned = re.sub(r"^```[a-z]*\n?", "", cleaned)
    cleaned = re.sub(r"```$", "", cleaned.rstrip()).strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return ComplianceAnalysis(
            compliant=False,
            summary=raw[:500],
            findings=[
                ComplianceFinding(
                    status="needs_review",
                    issue="LLM response could not be parsed as structured JSON",
                    recommendation="Review the raw response above",
                )
            ],
        )

    findings = []
    for f in data.get("findings", []):
        findings.append(
            ComplianceFinding(
                status=f.get("status", "needs_review"),
                issue=f.get("issue", ""),
                relevant_law=f.get("relevant_law", ""),
                recommendation=f.get("recommendation", ""),
            )
        )

    return ComplianceAnalysis(
        compliant=bool(data.get("compliant", False)),
        summary=data.get("summary", ""),
        findings=findings,
    )
