import uuid

import pytest
from sqlalchemy import select

from db.models import Challenge


@pytest.mark.asyncio
async def test_insert_and_read_challenge(db):
    challenge = Challenge(
        id=uuid.uuid4(),
        slug="smoke-test",
        order_number=999,
        title="Smoke Test",
        difficulty="Easy",
        description="Verifies the DB fixture round-trips correctly.",
        starter_code="f:{[x] x}",
        points=1,
    )
    db.add(challenge)
    await db.flush()

    result = await db.execute(select(Challenge).where(Challenge.slug == "smoke-test"))
    row = result.scalar_one()
    assert row.title == "Smoke Test"
    assert row.points == 1
