"""Jurisdiction CRUD service."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.jurisdictions.models import Jurisdiction


async def list_jurisdictions(db: AsyncSession) -> list[Jurisdiction]:
    result = await db.execute(select(Jurisdiction).order_by(Jurisdiction.created_at))
    return list(result.scalars().all())


async def get_jurisdiction(db: AsyncSession, jurisdiction_id: uuid.UUID) -> Jurisdiction | None:
    result = await db.execute(select(Jurisdiction).where(Jurisdiction.id == jurisdiction_id))
    return result.scalar_one_or_none()


async def create_jurisdiction(
    db: AsyncSession,
    name: str,
    description: str | None,
    country_code: str | None = None,
    region: str | None = None,
    content_types: list[str] | None = None,
) -> Jurisdiction:
    j = Jurisdiction(
        name=name,
        description=description,
        country_code=country_code,
        region=region,
        content_types=content_types,
    )
    db.add(j)
    await db.commit()
    await db.refresh(j)
    return j


async def delete_jurisdiction(db: AsyncSession, jurisdiction_id: uuid.UUID) -> bool:
    j = await get_jurisdiction(db, jurisdiction_id)
    if j is None:
        return False
    await db.delete(j)
    await db.commit()
    return True
