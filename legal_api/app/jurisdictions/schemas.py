"""Pydantic schemas for jurisdiction endpoints."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class JurisdictionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    country_code: Optional[str] = Field(None, max_length=5, description="ISO country code (e.g., DE, US, TR)")
    region: Optional[str] = Field(None, max_length=10, description="Region code: DE, EU, TR, US, FR, IT, ES, NL")
    content_types: Optional[list[str]] = Field(None, description="Content types: statute, court_decision, regulation")


class JurisdictionResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    country_code: Optional[str]
    region: Optional[str]
    content_types: Optional[list[str]]
    created_at: datetime

    model_config = {"from_attributes": True}
