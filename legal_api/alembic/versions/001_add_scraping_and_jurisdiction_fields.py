"""Initial schema: users, jurisdictions (with scraping fields), scrape_jobs, scrape_logs.

Revision ID: 001_scraping
Revises:
Create Date: 2026-05-09
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001_scraping"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── Users table ───────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean, server_default=sa.text("false"), nullable=False),
        sa.Column("is_admin", sa.Boolean, server_default=sa.text("false"), nullable=False),
        sa.Column("verification_token", sa.String(255), nullable=True),
        sa.Column("verification_expires", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Jurisdictions table (includes new scraping metadata columns) ──────────
    op.create_table(
        "jurisdictions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("country_code", sa.String(5), nullable=True, index=True),
        sa.Column("region", sa.String(10), nullable=True, index=True),
        sa.Column("content_types", postgresql.ARRAY(sa.String(50)), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Scrape enums ─────────────────────────────────────────────────────────
    scrape_status = postgresql.ENUM("pending", "running", "done", "failed", name="scrape_status", create_type=False)
    scrape_status.create(op.get_bind(), checkfirst=True)

    scrape_log_status = postgresql.ENUM("ingested", "skipped_duplicate", "failed", name="scrape_log_status", create_type=False)
    scrape_log_status.create(op.get_bind(), checkfirst=True)

    # ── Scrape jobs table ────────────────────────────────────────────────────
    op.create_table(
        "scrape_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("jurisdiction_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("jurisdictions.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("source", sa.String(100), nullable=False),
        sa.Column("status", scrape_status, nullable=False, server_default="pending"),
        sa.Column("documents_found", sa.Integer, server_default="0"),
        sa.Column("documents_ingested", sa.Integer, server_default="0"),
        sa.Column("documents_skipped", sa.Integer, server_default="0"),
        sa.Column("error", sa.Text, nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Scrape logs table ────────────────────────────────────────────────────
    op.create_table(
        "scrape_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("job_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("scrape_jobs.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("document_title", sa.String(500), nullable=False),
        sa.Column("source_url", sa.Text, nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False, index=True),
        sa.Column("content_type", sa.String(50), nullable=False),
        sa.Column("status", scrape_log_status, nullable=False),
        sa.Column("error", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("scrape_logs")
    op.drop_table("scrape_jobs")
    op.execute("DROP TYPE IF EXISTS scrape_log_status")
    op.execute("DROP TYPE IF EXISTS scrape_status")
    op.drop_table("jurisdictions")
    op.drop_table("users")
