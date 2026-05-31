"""Re-embed all chunks for a jurisdiction with a different BGE_MODEL.

Usage:
    BGE_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 \
    DATA_BASE_DIR=/abs/path/to/legal_api/data \
    python reembed.py <jurisdiction_uuid>
"""

from __future__ import annotations

import argparse
import logging
import os
import pickle
import sys

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from app.rag.config import LegalRagConfig
from app.rag.ingest.embedder import FaissEmbedder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("reembed")


def main(jurisdiction_id: str) -> int:
    base = os.getenv("DATA_BASE_DIR", "./data")
    data_dir = os.path.join(base, jurisdiction_id)
    chunks_path = os.path.join(data_dir, "chunks.pkl")
    if not os.path.exists(chunks_path):
        logger.error("chunks.pkl not found at %s", chunks_path)
        return 1

    with open(chunks_path, "rb") as f:
        chunks = pickle.load(f)
    logger.info("Loaded %d chunks from %s", len(chunks), chunks_path)

    cfg = LegalRagConfig(data_dir=data_dir)
    logger.info("Using BGE_MODEL=%s", cfg.BGE_MODEL)

    embedder = FaissEmbedder(cfg)
    embedder.build_index(chunks)
    embedder.save()
    logger.info("Done. New FAISS index has %d vectors.", len(chunks))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jurisdiction_id", type=str)
    args = parser.parse_args()
    sys.exit(main(args.jurisdiction_id))
