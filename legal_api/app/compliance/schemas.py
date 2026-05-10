"""Schemas for document compliance checking."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from app.rag.models import Citation


class ComplianceFinding(BaseModel):
    status: str = Field(
        description="One of: compliant, non_compliant, needs_review",
    )
    issue: str
    relevant_law: str = ""
    recommendation: str = ""
    citation: Optional[Citation] = None


class ComplianceAnalysis(BaseModel):
    compliant: bool
    summary: str
    findings: List[ComplianceFinding] = Field(default_factory=list)


class ComplianceResponse(BaseModel):
    document_name: str
    jurisdiction_id: str
    jurisdiction_name: str
    question: str
    analysis: ComplianceAnalysis
    citations: List[Citation] = Field(default_factory=list)
