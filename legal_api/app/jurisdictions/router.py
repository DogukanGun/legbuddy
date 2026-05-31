"""Jurisdiction routes: CRUD + ingest + query."""

from __future__ import annotations

import asyncio
import json
import logging
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_admin_user, get_current_user
from app.auth.models import User
from app.database import get_db
from app.jurisdictions import registry
from app.jurisdictions.schemas import JurisdictionCreate, JurisdictionResponse
from app.jurisdictions.service import (
    create_jurisdiction,
    delete_jurisdiction,
    get_jurisdiction,
    list_jurisdictions,
)
from app.rag.models import IngestStatus, QueryRequest, QueryResponse
from app.rag.guard import validate_legal_query

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/jurisdictions", tags=["jurisdictions"])


@router.get("", response_model=list[JurisdictionResponse])
async def list_j(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list:
    return await list_jurisdictions(db)


@router.post("", response_model=JurisdictionResponse, status_code=status.HTTP_201_CREATED)
async def create_j(
    body: JurisdictionCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> JurisdictionResponse:
    j = await create_jurisdiction(
        db, body.name, body.description, body.country_code, body.region, body.content_types
    )
    # Pre-warm pipeline
    asyncio.create_task(registry.get_or_create(str(j.id)))
    return j


@router.delete("/{jurisdiction_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_j(
    jurisdiction_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
):
    deleted = await delete_jurisdiction(db, jurisdiction_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jurisdiction not found")
    registry.remove(str(jurisdiction_id))


# ── Ingest ────────────────────────────────────────────────────────────────────

@router.post("/{jurisdiction_id}/ingest/pdf")
async def ingest_pdf(
    jurisdiction_id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> dict:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jurisdiction not found")

    if file.content_type not in ("application/pdf", "text/plain") and not (
        file.filename or ""
    ).lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    pipeline = await registry.get_or_create(str(jurisdiction_id))
    ingest_id = await pipeline.ingest(pdf_bytes, file.filename or "document")
    return {"ingest_id": ingest_id, "status": "pending"}


@router.get("/{jurisdiction_id}/ingest/status/{ingest_id}", response_model=IngestStatus)
async def ingest_status(
    jurisdiction_id: uuid.UUID,
    ingest_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> IngestStatus:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jurisdiction not found")

    pipeline = await registry.get_or_create(str(jurisdiction_id))
    s = pipeline.ingest_status(ingest_id)
    if s is None:
        raise HTTPException(status_code=404, detail=f"Ingest job {ingest_id} not found")
    return s


# ── Query ─────────────────────────────────────────────────────────────────────

@router.post("/{jurisdiction_id}/query", response_model=QueryResponse)
async def query(
    jurisdiction_id: uuid.UUID,
    req: QueryRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> QueryResponse:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jurisdiction not found")

    if req.stream:
        raise HTTPException(status_code=400, detail="Use /api/events for streaming")

    pipeline = await registry.get_or_create(str(jurisdiction_id))

    # Guard layer: validate query is legal-related
    is_legal, reason = await validate_legal_query(req.message, pipeline.llm)
    if not is_legal:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=reason
        )

    try:
        return await pipeline.query(req)
    except Exception as e:
        logger.error("Query error for jurisdiction %s: %s", jurisdiction_id, e)
        raise HTTPException(status_code=500, detail=str(e))


# ── SSE ───────────────────────────────────────────────────────────────────────

@router.get("/{jurisdiction_id}/events")
async def sse_events(
    jurisdiction_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> StreamingResponse:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jurisdiction not found")

    async def _gen():
        pipeline = await registry.get_or_create(str(jurisdiction_id))
        while True:
            if await request.is_disconnected():
                break
            for ingest_id, s in list(pipeline.orchestrator._status.items()):
                if s.status in ("processing", "pending"):
                    data = json.dumps({
                        "kind": "ingest-progress",
                        "ingest_id": ingest_id,
                        "progress": s.progress,
                        "chunk_count": s.chunk_count,
                        "entity_count": s.entity_count,
                        "filename": s.filename,
                    })
                    yield f"data: {data}\n\n"
            await asyncio.sleep(1.5)

    return StreamingResponse(_gen(), media_type="text/event-stream")
