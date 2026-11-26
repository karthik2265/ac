"""add solution_code to completions

Revision ID: a1b2c3d4e5f6
Revises: 33fadcea6d1c
Create Date: 2026-11-26 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f6'
down_revision = '33fadcea6d1c'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('completions', sa.Column('solution_code', sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column('completions', 'solution_code')
