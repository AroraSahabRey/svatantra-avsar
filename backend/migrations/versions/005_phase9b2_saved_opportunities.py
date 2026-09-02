"""Phase 9B.2 — Saved Opportunities

Revision ID: 005
Revises: 004
Create Date: 2026-08-30
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision = "005"
down_revision = "004_phase9b_user_accounts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "saved_opportunities",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("opportunity_id", UUID(as_uuid=True), sa.ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("user_id", "opportunity_id", name="uq_saved_opportunity_user_opp"),
    )
    op.create_index("ix_saved_opportunities_user_id", "saved_opportunities", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_saved_opportunities_user_id", table_name="saved_opportunities")
    op.drop_table("saved_opportunities")
