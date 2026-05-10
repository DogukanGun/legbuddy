"""Auth endpoints: register, verify, login."""

from __future__ import annotations

import asyncio
import logging
from datetime import timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.auth.service import (
    create_access_token,
    get_user_by_email,
    get_user_by_token,
    register_user,
    send_verification_email,
    verify_password,
)
from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.config import config
from app.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> dict:
    existing = await get_user_by_email(db, body.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = await register_user(db, body.email, body.password)

    if not config.SMTP_USER:
        # No SMTP configured — auto-activate for development/Docker
        user.is_active = True
        await db.commit()
        return {"message": "Registration successful. You can now log in (email verification skipped — no SMTP configured)."}

    background_tasks.add_task(_send_email_bg, body.email, user.verification_token)
    return {"message": "Registration successful. Check your email to verify your account."}


def _send_email_bg(email: str, token: str) -> None:
    try:
        send_verification_email(email, token)
    except Exception as e:
        logger.error("Background email task failed: %s", e)


@router.get("/verify")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)) -> dict:
    from datetime import datetime
    user = await get_user_by_token(db, token)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token")

    if user.verification_expires and user.verification_expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification token expired")

    user.is_active = True
    user.verification_token = None
    user.verification_expires = None
    await db.commit()
    return {"message": "Email verified. You can now log in."}


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    user = await get_user_by_email(db, body.email)
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please check your inbox.",
        )
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
