"""Compliance router: upload a document and check it against a jurisdiction's laws."""

from __future__ import annotations

import logging
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.database import get_db
from app.jurisdictions.service import get_jurisdiction
from app.compliance.schemas import ComplianceResponse
from app.compliance.service import extract_text_from_bytes, run_compliance_check

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/jurisdictions", tags=["compliance"])


@router.post(
    "/{jurisdiction_id}/compliance/check",
    response_model=ComplianceResponse,
)
async def check_compliance(
    jurisdiction_id: uuid.UUID,
    file: UploadFile = File(...),
    question: str = Form(..., description="What to check, e.g. 'Is this GDPR compliant?'"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ComplianceResponse:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Jurisdiction not found",
        )

    allowed_types = ("application/pdf", "text/plain")
    allowed_ext = (".pdf", ".txt")
    fname = file.filename or "document"
    if file.content_type not in allowed_types and not fname.lower().endswith(allowed_ext):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and TXT files are supported",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file",
        )

    try:
        document_text = extract_text_from_bytes(raw_bytes, fname)
    except Exception as e:
        logger.error("Text extraction failed for %s: %s", fname, e)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract text from file: {e}",
        )

    if not document_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No readable text found in the uploaded file",
        )

    analysis, citations = await run_compliance_check(
        jurisdiction_id=str(jurisdiction_id),
        document_text=document_text,
        question=question,
    )

    return ComplianceResponse(
        document_name=fname,
        jurisdiction_id=str(jurisdiction_id),
        jurisdiction_name=j.name,
        question=question,
        analysis=analysis,
        citations=citations,
    )
