"""Cross-jurisdiction search: fan out queries to multiple RAG pipelines."""

from __future__ import annotations

import asyncio
import logging
import uuid
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.jurisdictions import registry
from app.jurisdictions.models import Jurisdiction
from app.jurisdictions.service import get_jurisdiction, list_jurisdictions
from app.rag.models import QueryRequest
from app.search.schemas import JurisdictionSearchResult

logger = logging.getLogger(__name__)


async def _query_single(
    jurisdiction: Jurisdiction,
    query: str,
) -> JurisdictionSearchResult:
    """Run a query against a single jurisdiction's pipeline."""
    try:
        pipeline = await registry.get_or_create(str(jurisdiction.id))
        req = QueryRequest(message=query)
        resp = await pipeline.query(req)
        return JurisdictionSearchResult(
            jurisdiction_id=str(jurisdiction.id),
            jurisdiction_name=jurisdiction.name,
            response=resp.response,
            citations=resp.citations,
            task_type=resp.task_type,
        )
    except Exception as e:
        logger.error("Search failed for jurisdiction %s: %s", jurisdiction.name, e)
        return JurisdictionSearchResult(
            jurisdiction_id=str(jurisdiction.id),
            jurisdiction_name=jurisdiction.name,
            response="",
            error=str(e),
        )


async def search_across_jurisdictions(
    db: AsyncSession,
    query: str,
    jurisdiction_ids: Optional[List[uuid.UUID]] = None,
) -> List[JurisdictionSearchResult]:
    """Search across multiple jurisdictions concurrently."""
    if jurisdiction_ids:
        jurisdictions = []
        for jid in jurisdiction_ids:
            j = await get_jurisdiction(db, jid)
            if j is not None:
                jurisdictions.append(j)
    else:
        jurisdictions = await list_jurisdictions(db)

    if not jurisdictions:
        return []

    tasks = [_query_single(j, query) for j in jurisdictions]
    results = await asyncio.gather(*tasks, return_exceptions=False)
    return [r for r in results if r.response or r.error]
