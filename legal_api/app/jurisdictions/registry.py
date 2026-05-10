"""In-memory registry of per-jurisdiction RagPipeline instances."""

from __future__ import annotations

import logging
import os

from app.config import config
from app.rag.config import LegalRagConfig
from app.rag.pipeline import RagPipeline

logger = logging.getLogger(__name__)

_registry: dict[str, RagPipeline] = {}


async def get_or_create(jurisdiction_id: str) -> RagPipeline:
    if jurisdiction_id not in _registry:
        data_dir = os.path.join(config.DATA_BASE_DIR, str(jurisdiction_id))
        cfg = LegalRagConfig(data_dir=data_dir)
        pipeline = RagPipeline(config=cfg)
        await pipeline.initialize()
        _registry[jurisdiction_id] = pipeline
        logger.info("Pipeline initialized for jurisdiction %s", jurisdiction_id)
    return _registry[jurisdiction_id]


def remove(jurisdiction_id: str) -> None:
    _registry.pop(jurisdiction_id, None)
