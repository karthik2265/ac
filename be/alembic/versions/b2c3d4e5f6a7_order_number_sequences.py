"""auto-increment sequences for order_number columns

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-11-26 00:00:00.000000
"""
from alembic import op

revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SEQUENCE challenges_order_number_seq")
    op.execute("SELECT setval('challenges_order_number_seq', (SELECT COALESCE(MAX(order_number), 0) FROM challenges))")
    op.execute("ALTER TABLE challenges ALTER COLUMN order_number SET DEFAULT nextval('challenges_order_number_seq')")

    op.execute("CREATE SEQUENCE test_cases_order_number_seq")
    op.execute("SELECT setval('test_cases_order_number_seq', (SELECT COALESCE(MAX(order_number), 0) FROM test_cases))")
    op.execute("ALTER TABLE test_cases ALTER COLUMN order_number SET DEFAULT nextval('test_cases_order_number_seq')")


def downgrade() -> None:
    op.execute("ALTER TABLE challenges ALTER COLUMN order_number DROP DEFAULT")
    op.execute("DROP SEQUENCE challenges_order_number_seq")
    op.execute("ALTER TABLE test_cases ALTER COLUMN order_number DROP DEFAULT")
    op.execute("DROP SEQUENCE test_cases_order_number_seq")
