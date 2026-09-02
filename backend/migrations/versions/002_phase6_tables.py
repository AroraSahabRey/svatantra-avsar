"""phase6 tables

Revision ID: 002_phase6
Revises: 001_initial
Create Date: 2026-08-29

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_phase6'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add Phase 6 tables and missing columns."""
    
    # ── Add missing columns to opportunities ──
    op.add_column('opportunities', sa.Column('pipeline_status', sa.String(50), server_default='discovered'))
    op.add_column('opportunities', sa.Column('verified_by', sa.String(255), nullable=True))
    op.add_column('opportunities', sa.Column('verification_notes', sa.Text, nullable=True))
    op.add_column('opportunities', sa.Column('last_checked_at', sa.DateTime, nullable=True))
    op.add_column('opportunities', sa.Column('source_id', sa.String(255), nullable=True))
    op.add_column('opportunities', sa.Column('data_version', sa.Integer, server_default='1'))
    op.add_column('opportunities', sa.Column('expires_at', sa.DateTime, nullable=True))
    op.add_column('opportunities', sa.Column('review_after', sa.DateTime, nullable=True))
    
    # Create indexes for new columns
    op.create_index('ix_opportunities_pipeline_status', 'opportunities', ['pipeline_status'])
    op.create_index('ix_opportunities_verification_status', 'opportunities', ['verification_status'])
    op.create_index('ix_opportunities_is_demo', 'opportunities', ['is_demo'])
    
    # ── source_snapshots ──
    op.create_table(
        'source_snapshots',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('source_url', sa.String(500), nullable=False),
        sa.Column('source_type', sa.String(50), nullable=True),
        sa.Column('retrieved_at', sa.DateTime, nullable=False),
        sa.Column('content_hash', sa.String(64), nullable=True),
        sa.Column('raw_content_path', sa.String(500), nullable=True),
        sa.Column('content_size_bytes', sa.Integer, nullable=True),
        sa.Column('content_type', sa.String(100), nullable=True),
        sa.Column('http_status', sa.Integer, nullable=True),
        sa.Column('extraction_status', sa.String(50), server_default='pending'),
        sa.Column('extraction_notes', sa.Text, nullable=True),
    )
    
    # ── opportunity_versions ──
    op.create_table(
        'opportunity_versions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('version_number', sa.Integer, nullable=False),
        sa.Column('changed_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('changed_by', sa.String(255), nullable=True),
        sa.Column('changed_fields', postgresql.JSONB, nullable=True),
        sa.Column('change_reason', sa.Text, nullable=True),
        sa.Column('snapshot', postgresql.JSONB, nullable=True),
        sa.UniqueConstraint('opportunity_id', 'version_number', name='uq_opportunity_version'),
    )
    
    # ── opportunity_reviews ──
    op.create_table(
        'opportunity_reviews',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('review_status', sa.String(50), nullable=False),
        sa.Column('reviewer_notes', sa.Text, nullable=True),
        sa.Column('reviewed_by', sa.String(255), nullable=True),
        sa.Column('reviewed_at', sa.DateTime, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    
    # ── source_registry ──
    op.create_table(
        'source_registry',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('domain', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('source_type', sa.String(50), nullable=False),
        sa.Column('state', sa.String(100), nullable=True),
        sa.Column('is_verified', sa.Boolean, server_default='false'),
        sa.Column('verified_at', sa.DateTime, nullable=True),
        sa.Column('website_url', sa.String(500), nullable=True),
        sa.Column('notes', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    
    # ── data_import_logs ──
    op.create_table(
        'data_import_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('import_batch', sa.String(255), nullable=False),
        sa.Column('import_type', sa.String(50), nullable=False),
        sa.Column('started_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime, nullable=True),
        sa.Column('status', sa.String(50), server_default='running'),
        sa.Column('total_records', sa.Integer, server_default='0'),
        sa.Column('successful_records', sa.Integer, server_default='0'),
        sa.Column('failed_records', sa.Integer, server_default='0'),
        sa.Column('error_details', postgresql.JSONB, nullable=True),
        sa.Column('notes', sa.Text, nullable=True),
    )


def downgrade() -> None:
    """Remove Phase 6 tables and columns."""
    op.drop_table('data_import_logs')
    op.drop_table('source_registry')
    op.drop_table('opportunity_reviews')
    op.drop_table('opportunity_versions')
    op.drop_table('source_snapshots')
    
    op.drop_index('ix_opportunities_is_demo', table_name='opportunities')
    op.drop_index('ix_opportunities_verification_status', table_name='opportunities')
    op.drop_index('ix_opportunities_pipeline_status', table_name='opportunities')
    
    op.drop_column('opportunities', 'review_after')
    op.drop_column('opportunities', 'expires_at')
    op.drop_column('opportunities', 'data_version')
    op.drop_column('opportunities', 'source_id')
    op.drop_column('opportunities', 'last_checked_at')
    op.drop_column('opportunities', 'verification_notes')
    op.drop_column('opportunities', 'verified_by')
    op.drop_column('opportunities', 'pipeline_status')
