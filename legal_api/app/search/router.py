"""Search router: cross-jurisdiction text search."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.database import get_db
from app.search.schemas import SearchRequest, SearchResponse
from app.search.service import search_across_jurisdictions

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("", response_model=SearchResponse)
async def search(
    body: SearchRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> SearchResponse:
    results = await search_across_jurisdictions(
        db,
        query=body.query,
        jurisdiction_ids=body.jurisdiction_ids or None,
    )
    return SearchResponse(query=body.query, results=results)
