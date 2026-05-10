"""Pydantic schemas for scraping API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ScrapeRunRequest(BaseModel):
    jurisdiction_id: uuid.UUID
    source: str = Field(
        ...,
        description="Source identifier: germany_statutes, germany_court, eurlex, turkey_legislation, "
        "turkey_court, usa_govinfo, usa_courtlistener, france, italy, spain, netherlands",
    )
    max_documents: Optional[int] = Field(
        None, description="Maximum number of documents to scrape (None = all)"
    )


class ScrapeJobResponse(BaseModel):
    id: uuid.UUID
    jurisdiction_id: uuid.UUID
    source: str
    status: str
    documents_found: int
    documents_ingested: int
    documents_skipped: int
    error: Optional[str]
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class ScrapeLogResponse(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    document_title: str
    source_url: str
    content_type: str
    status: str
    error: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
