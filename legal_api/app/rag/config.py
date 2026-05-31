"""Per-jurisdiction RAG configuration. LLM settings come from env; paths are derived from data_dir."""

from __future__ import annotations

import os


class LegalRagConfig:
    def __init__(self, data_dir: str) -> None:
        self.DATA_DIR = data_dir
        self.FAISS_INDEX_PATH = os.path.join(data_dir, "faiss.index")
        self.BM25_PATH = os.path.join(data_dir, "bm25.pkl")
        self.GRAPH_PATH = os.path.join(data_dir, "kg.gpickle")
        self.CHUNKS_PATH = os.path.join(data_dir, "chunks.pkl")

        # LLM — switch via LLM_PROVIDER=anthropic|openai
        self.LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
        self.ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
        self.ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
        self.OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
        # Optional: point the OpenAI client at a compatible endpoint (e.g. Ollama at http://localhost:11434/v1)
        self.OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")
        self.LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))

        # Embedding / retrieval
        self.BGE_MODEL = os.getenv("BGE_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.RERANKER_MODEL = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")
        self.ENABLE_RERANKER = os.getenv("ENABLE_RERANKER", "false").lower() in ("true", "1", "yes")
        self.RERANKER_USE_FP16 = os.getenv("RERANKER_USE_FP16", "false").lower() in ("true", "1", "yes")
        self.TOP_K_DENSE = int(os.getenv("TOP_K_DENSE", "30"))
        self.TOP_K_SPARSE = int(os.getenv("TOP_K_SPARSE", "30"))
        self.TOP_K_FUSED = int(os.getenv("TOP_K_FUSED", "20"))
        self.TOP_K_RERANKED = int(os.getenv("TOP_K_RERANKED", "10"))
        self.RRF_K = int(os.getenv("RRF_K", "60"))
        self.RRF_WEIGHT_DENSE = float(os.getenv("RRF_WEIGHT_DENSE", "0.6"))
        self.RRF_WEIGHT_SPARSE = float(os.getenv("RRF_WEIGHT_SPARSE", "0.4"))

        # Graph
        self.GRAPH_MIN_EDGE_WEIGHT_FOR_EXPANSION = float(os.getenv("GRAPH_MIN_EDGE_WEIGHT", "2.0"))
        self.PAGERANK_BOOST = float(os.getenv("PAGERANK_BOOST", "5.0"))

        # Ingest
        self.LLM_EXTRACTION_CONCURRENCY = int(os.getenv("LLM_EXTRACTION_CONCURRENCY", "3"))
        self.SEMANTIC_ALIGNMENT_MAX_EDGES = int(os.getenv("SEMANTIC_ALIGNMENT_MAX_EDGES", "60"))
        self.ENABLE_SEMANTIC_ALIGNMENT = os.getenv("ENABLE_SEMANTIC_ALIGNMENT", "true").lower() in ("true", "1", "yes")
