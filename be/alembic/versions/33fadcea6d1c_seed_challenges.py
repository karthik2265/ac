"""seed challenges

Revision ID: 33fadcea6d1c
Revises: 2a0f38b162d5
Create Date: 2026-11-24 16:42:22.077090

"""
import uuid
from alembic import op
import sqlalchemy as sa

revision = "33fadcea6d1c"
down_revision = "2a0f38b162d5"
branch_labels = None
depends_on = None

sum_list_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
running_sum_id = uuid.UUID("00000000-0000-0000-0000-000000000002")


def upgrade() -> None:
    challenges = sa.table(
        "challenges",
        sa.column("id"), sa.column("slug"), sa.column("order_number"),
        sa.column("title"), sa.column("difficulty"), sa.column("description"),
        sa.column("starter_code"), sa.column("points"),
    )
    test_cases = sa.table(
        "test_cases",
        sa.column("id"), sa.column("challenge_id"), sa.column("input"),
        sa.column("expected"), sa.column("hidden"), sa.column("order_number"),
    )

    op.bulk_insert(challenges, [
        {
            "id": sum_list_id,
            "slug": "sum-list",
            "order_number": 1,
            "title": "Sum a List",
            "difficulty": "Easy",
            "description": (
                "Given a list of integers, return their sum.\n\n"
                "**Example:**\n```\nInput:  1 2 3 4 5\nOutput: 15\n```"
            ),
            "starter_code": "f:{[x]\n  }",
            "points": 1,
        },
        {
            "id": running_sum_id,
            "slug": "running-sum",
            "order_number": 2,
            "title": "Running Sum",
            "difficulty": "Easy",
            "description": (
                "Given a list of integers, return the cumulative (running) sum — "
                "each element in the output is the sum of all elements up to and "
                "including that position.\n\n"
                "**Example:**\n```\nInput:  1 2 3 4 5\nOutput: 1 3 6 10 15\n```"
            ),
            "starter_code": "f:{[x]\n  }",
            "points": 1,
        },
    ])

    op.bulk_insert(test_cases, [
        # sum-list
        {"id": uuid.uuid4(), "challenge_id": sum_list_id, "input": "1 2 3 4 5",     "expected": "15",   "hidden": False, "order_number": 1},
        {"id": uuid.uuid4(), "challenge_id": sum_list_id, "input": "0 0 0",          "expected": "0",    "hidden": False, "order_number": 2},
        {"id": uuid.uuid4(), "challenge_id": sum_list_id, "input": "til 100",        "expected": "4950", "hidden": True,  "order_number": 3},
        {"id": uuid.uuid4(), "challenge_id": sum_list_id, "input": "1000 2000 3000", "expected": "6000", "hidden": True,  "order_number": 4},
        # running-sum
        {"id": uuid.uuid4(), "challenge_id": running_sum_id, "input": "1 2 3 4 5",   "expected": "1 3 6 10 15", "hidden": False, "order_number": 1},
        {"id": uuid.uuid4(), "challenge_id": running_sum_id, "input": "2 2 2",        "expected": "2 4 6",       "hidden": False, "order_number": 2},
        {"id": uuid.uuid4(), "challenge_id": running_sum_id, "input": "til 5",        "expected": "0 1 3 6 10",  "hidden": True,  "order_number": 3},
        {"id": uuid.uuid4(), "challenge_id": running_sum_id, "input": "10 20 30 40",  "expected": "10 30 60 100","hidden": True,  "order_number": 4},
    ])


def downgrade() -> None:
    op.execute("DELETE FROM test_cases WHERE challenge_id IN ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000002')")
    op.execute("DELETE FROM challenges WHERE id IN ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000002')")
