"""Ingest orchestrator: PDF/text → chunks → FAISS + BM25 + graph."""

from __future__ import annotations

import asyncio
import logging
import os
import pickle
import uuid
from typing import TYPE_CHECKING, Dict, List, Optional

from app.rag.ingest.chunker import ArticleChunker, Chunk
from app.rag.ingest.embedder import FaissEmbedder
from app.rag.ingest.bm25_builder import BM25Index
from app.rag.ingest.graph_builder import KnowledgeGraphBuilder
from app.rag.models import IngestStatus

if TYPE_CHECKING:
    from app.rag.config import LegalRagConfig

logger = logging.getLogger(__name__)


class IngestOrchestrator:
    def __init__(
        self,
        config: "LegalRagConfig",
        embedder: FaissEmbedder,
        bm25: BM25Index,
        graph_builder: KnowledgeGraphBuilder,
        chunk_store: "ChunkStore",
    ) -> None:
        self._cfg = config
        self.embedder = embedder
        self.bm25 = bm25
        self.graph_builder = graph_builder
        self.chunk_store = chunk_store
        self._status: Dict[str, IngestStatus] = {}

    def get_status(self, ingest_id: str) -> Optional[IngestStatus]:
        return self._status.get(ingest_id)

    async def run(self, pdf_bytes: bytes, filename: str) -> str:
        ingest_id = str(uuid.uuid4())
        status = IngestStatus(ingest_id=ingest_id, status="pending", filename=filename)
        self._status[ingest_id] = status
        asyncio.create_task(self._run_ingest(ingest_id, pdf_bytes, filename))
        return ingest_id

    async def run_text(self, text: str, filename: str, *, blocking: bool = False) -> str:
        """Ingest pre-extracted plaintext (bypasses PDF extraction).

        Set blocking=True to await completion (for scraping pipelines).
        """
        ingest_id = str(uuid.uuid4())
        status = IngestStatus(ingest_id=ingest_id, status="pending", filename=filename)
        self._status[ingest_id] = status
        if blocking:
            await self._run_ingest_text(ingest_id, text, filename)
        else:
            asyncio.create_task(self._run_ingest_text(ingest_id, text, filename))
        return ingest_id

    async def _run_ingest(self, ingest_id: str, pdf_bytes: bytes, filename: str) -> None:
        status = self._status[ingest_id]
        try:
            status.status = "processing"

            status.progress = 0.05
            text = await asyncio.get_event_loop().run_in_executor(None, _extract_text, pdf_bytes)
            if not text.strip():
                raise ValueError("No text extracted from PDF")

            status.progress = 0.15
            chunker = ArticleChunker()
            chunks: List[Chunk] = await asyncio.get_event_loop().run_in_executor(
                None, chunker.chunk, text, filename
            )
            if not chunks:
                raise ValueError("No chunks produced")
            status.chunk_count = len(chunks)
            logger.info("[%s] %d chunks from %s", ingest_id, len(chunks), filename)

            existing_chunks = self.chunk_store.all()
            all_chunks = existing_chunks + chunks
            await asyncio.get_event_loop().run_in_executor(None, self.chunk_store.save_all, all_chunks)
            status.progress = 0.25

            status.progress = 0.35
            await asyncio.get_event_loop().run_in_executor(None, self.embedder.add_chunks, chunks)
            await asyncio.get_event_loop().run_in_executor(None, self.embedder.save)
            status.progress = 0.50

            await asyncio.get_event_loop().run_in_executor(None, self.bm25.build, all_chunks)
            await asyncio.get_event_loop().run_in_executor(None, self.bm25.save)
            status.progress = 0.60

            status.progress = 0.65
            if os.getenv("ENABLE_KG_INGEST", "true").lower() in ("true", "1", "yes"):
                G = await self.graph_builder.build_full(chunks)
                status.entity_count = G.number_of_nodes()
                status.progress = 0.90

                existing_G = self.graph_builder.load()
                if existing_G is not None:
                    G = _merge_graphs(existing_G, G)
                    self.graph_builder.compute_communities(G)
                    self.graph_builder.compute_pagerank(G)

                await asyncio.get_event_loop().run_in_executor(None, self.graph_builder.save, G)
                logger.info("[%s] Ingest done: %d chunks, %d entities", ingest_id, len(chunks), G.number_of_nodes())
            else:
                logger.info("[%s] Ingest done: %d chunks (KG skipped via ENABLE_KG_INGEST=false)", ingest_id, len(chunks))
            status.progress = 1.0
            status.status = "done"

        except Exception as e:
            logger.error("[%s] Ingest failed: %s", ingest_id, e)
            status.status = "failed"
            status.error = str(e)

    async def _run_ingest_text(self, ingest_id: str, text: str, filename: str) -> None:
        MAX_CHUNKS = int(os.getenv("MAX_CHUNKS_PER_DOC", "200"))

        status = self._status[ingest_id]
        try:
            status.status = "processing"
            status.progress = 0.15

            if not text.strip():
                raise ValueError("Empty text provided")

            chunker = ArticleChunker()
            chunks: List[Chunk] = chunker.chunk(text, filename)
            if not chunks:
                raise ValueError("No chunks produced")
            if len(chunks) > MAX_CHUNKS:
                logger.warning("[%s] Truncating %d→%d chunks for %s", ingest_id, len(chunks), MAX_CHUNKS, filename)
                chunks = chunks[:MAX_CHUNKS]
            status.chunk_count = len(chunks)
            logger.info("[%s] %d chunks from %s", ingest_id, len(chunks), filename)

            existing_chunks = self.chunk_store.all()
            all_chunks = existing_chunks + chunks
            self.chunk_store.save_all(all_chunks)
            status.progress = 0.25

            status.progress = 0.35
            self.embedder.add_chunks(chunks)
            self.embedder.save()
            status.progress = 0.50

            self.bm25.build(all_chunks)
            self.bm25.save()
            status.progress = 0.60

            # Graph building requires LLM — skip gracefully if unavailable or disabled
            entity_count = 0
            if os.getenv("ENABLE_KG_INGEST", "true").lower() not in ("true", "1", "yes"):
                logger.info("[%s] Skipping graph build (ENABLE_KG_INGEST=false)", ingest_id)
            else:
                try:
                    status.progress = 0.65
                    G = await self.graph_builder.build_full(chunks)
                    entity_count = G.number_of_nodes()
                    status.entity_count = entity_count
                    status.progress = 0.90

                    existing_G = self.graph_builder.load()
                    if existing_G is not None:
                        G = _merge_graphs(existing_G, G)
                        self.graph_builder.compute_communities(G)
                        self.graph_builder.compute_pagerank(G)

                    self.graph_builder.save(G)
                except RuntimeError as e:
                    if "API_KEY" in str(e) or "not set" in str(e):
                        logger.info("[%s] Skipping graph build (no LLM key configured)", ingest_id)
                    else:
                        raise

            status.progress = 1.0
            status.status = "done"
            logger.info("[%s] Text ingest done: %d chunks, %d entities", ingest_id, len(chunks), entity_count)

        except Exception as e:
            logger.error("[%s] Text ingest failed: %s", ingest_id, e)
            status.status = "failed"
            status.error = str(e)


class ChunkStore:
    def __init__(self, config: "LegalRagConfig") -> None:
        self._cfg = config
        self._chunks: List[Chunk] = []

    def load(self) -> bool:
        if not os.path.exists(self._cfg.CHUNKS_PATH):
            return False
        with open(self._cfg.CHUNKS_PATH, "rb") as f:
            self._chunks = pickle.load(f)
        return True

    def save_all(self, chunks: List[Chunk]) -> None:
        os.makedirs(self._cfg.DATA_DIR, exist_ok=True)
        with open(self._cfg.CHUNKS_PATH, "wb") as f:
            pickle.dump(chunks, f)
        self._chunks = chunks

    def all(self) -> List[Chunk]:
        return list(self._chunks)

    def by_id(self, chunk_id: str) -> Optional[Chunk]:
        for c in self._chunks:
            if c.chunk_id == chunk_id:
                return c
        return None


def _extract_text(pdf_bytes: bytes) -> str:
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

    try:
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(io.BytesIO(pdf_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        return text
    except Exception as e:
        raise RuntimeError(f"PDF text extraction failed: {e}") from e


def _merge_graphs(base, new):
    import networkx as nx
    G = nx.compose(base, new)
    for u, v, data in new.edges(data=True):
        if base.has_edge(u, v):
            G[u][v]["weight"] = base[u][v].get("weight", 0) + data.get("weight", 0)
            existing_edges = base[u][v].get("edges", [])
            new_edges = data.get("edges", [])
            G[u][v]["edges"] = list(set(existing_edges + new_edges))
    return G
