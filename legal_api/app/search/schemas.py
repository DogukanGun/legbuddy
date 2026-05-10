"""Schemas for cross-jurisdiction search."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.rag.models import Citation


class SearchRequest(BaseModel):
    query: str
    jurisdiction_ids: List[uuid.UUID] = Field(
        default_factory=list,
        description="Jurisdictions to search. Empty means search all.",
    )
    max_results_per_jurisdiction: int = Field(
        default=5, ge=1, le=20,
    )


class JurisdictionSearchResult(BaseModel):
    jurisdiction_id: str
    jurisdiction_name: str
    response: str
    citations: List[Citation] = Field(default_factory=list)
    task_type: str = ""
    error: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results: List[JurisdictionSearchResult] = Field(default_factory=list)
