"""initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2026-08-29

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial schema."""
    
    # ── opportunity_categories ──
    op.create_table(
        'opportunity_categories',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('slug', sa.String(100), unique=True, nullable=False, index=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('icon', sa.String(100), nullable=True),
        sa.Column('color', sa.String(7), nullable=True),
        sa.Column('sort_order', sa.Integer, default=0),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    
    # ── opportunities ──
    op.create_table(
        'opportunities',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunity_categories.id'), nullable=False),
        sa.Column('name', sa.String(500), nullable=False),
        sa.Column('slug', sa.String(500), unique=True, nullable=False, index=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('full_description', sa.Text, nullable=True),
        sa.Column('type', sa.String(100), nullable=True),
        sa.Column('scope', sa.String(50), nullable=True),
        sa.Column('state_availability', postgresql.JSONB, nullable=True),
        sa.Column('target_beneficiaries', sa.Text, nullable=True),
        sa.Column('benefits', sa.Text, nullable=True),
        sa.Column('required_documents', postgresql.JSONB, nullable=True),
        sa.Column('application_process', sa.Text, nullable=True),
        sa.Column('application_url', sa.String(500), nullable=True),
        sa.Column('application_opening_date', sa.Date, nullable=True),
        sa.Column('application_closing_date', sa.Date, nullable=True),
        sa.Column('exam_date', sa.Date, nullable=True),
        sa.Column('status', sa.String(50), default='active'),
        sa.Column('is_featured', sa.Boolean, default=False),
        sa.Column('source_organization', sa.String(255), nullable=True),
        sa.Column('official_website_url', sa.String(500), nullable=True),
        sa.Column('official_notification_url', sa.String(500), nullable=True),
        sa.Column('verification_status', sa.String(50), default='unverified'),
        sa.Column('last_verified_date', sa.Date, nullable=True),
        sa.Column('meta_title', sa.String(255), nullable=True),
        sa.Column('meta_description', sa.String(500), nullable=True),
        sa.Column('tags', postgresql.JSONB, nullable=True),
        sa.Column('is_demo', sa.Boolean, default=False),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_opportunities_state_availability', 'opportunities', ['state_availability'], postgresql_using='gin')
    op.create_index('ix_opportunities_tags', 'opportunities', ['tags'], postgresql_using='gin')
    
    # ── eligibility_rules ──
    op.create_table(
        'eligibility_rules',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('rule_group', sa.String(100), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('logic', sa.String(10), default='AND'),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    
    # ── eligibility_conditions ──
    op.create_table(
        'eligibility_conditions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('rule_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('eligibility_rules.id', ondelete='CASCADE'), nullable=False),
        sa.Column('field', sa.String(100), nullable=False),
        sa.Column('operator', sa.String(50), nullable=False),
        sa.Column('value', postgresql.JSONB, nullable=True),
        sa.Column('value_type', sa.String(50), nullable=True),
        sa.Column('group_name', sa.String(100), nullable=True),
        sa.Column('sort_order', sa.Integer, default=0),
    )
    op.create_index('ix_eligibility_conditions_rule_field', 'eligibility_conditions', ['rule_id', 'field'])
    
    # ── official_sources ──
    op.create_table(
        'official_sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('label', sa.String(255), nullable=False),
        sa.Column('url', sa.String(500), nullable=False),
        sa.Column('type', sa.String(50), nullable=True),
        sa.Column('is_primary', sa.Boolean, default=False),
    )
    
    # ── important_dates ──
    op.create_table(
        'important_dates',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('label', sa.String(255), nullable=False),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('date_end', sa.Date, nullable=True),
        sa.Column('is_tentative', sa.Boolean, default=False),
    )
    
    # ── benefits ──
    op.create_table(
        'benefits',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('amount', sa.String(100), nullable=True),
        sa.Column('sort_order', sa.Integer, default=0),
    )
    
    # ── documents ──
    op.create_table(
        'documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('opportunities.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('is_mandatory', sa.Boolean, default=True),
        sa.Column('sort_order', sa.Integer, default=0),
    )


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table('documents')
    op.drop_table('benefits')
    op.drop_table('important_dates')
    op.drop_table('official_sources')
    op.drop_index('ix_eligibility_conditions_rule_field', table_name='eligibility_conditions')
    op.drop_table('eligibility_conditions')
    op.drop_table('eligibility_rules')
    op.drop_index('ix_opportunities_tags', table_name='opportunities')
    op.drop_index('ix_opportunities_state_availability', table_name='opportunities')
    op.drop_table('opportunities')
    op.drop_table('opportunity_categories')
