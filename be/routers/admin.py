from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Challenge, TestCase
from db.session import get_db
from settings import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_admin_key(x_admin_key: str | None = Header(default=None)) -> None:
    if x_admin_key != settings.admin_api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing admin key")


class TestCaseIn(BaseModel):
    input: str
    expected: str
    hidden: bool
    order_number: int | None = None


class UpdateChallengeIn(BaseModel):
    title: str | None = None
    difficulty: str | None = None
    description: str | None = None
    starter_code: str | None = None
    points: int | None = None
    order_number: int | None = None


class CreateChallengeIn(BaseModel):
    slug: str
    order_number: int | None = None
    title: str
    difficulty: str
    description: str
    starter_code: str
    points: int
    test_cases: list[TestCaseIn]


@router.post("/challenges", status_code=201, dependencies=[Depends(require_admin_key)])
async def create_challenge(body: CreateChallengeIn, db: AsyncSession = Depends(get_db)):
    challenge_kwargs = dict(
        slug=body.slug,
        title=body.title,
        difficulty=body.difficulty,
        description=body.description,
        starter_code=body.starter_code,
        points=body.points,
    )
    if body.order_number is not None:
        challenge_kwargs["order_number"] = body.order_number

    challenge = Challenge(**challenge_kwargs)
    db.add(challenge)
    await db.flush()  # get challenge.id before inserting test cases

    for tc in body.test_cases:
        tc_kwargs = dict(
            challenge_id=challenge.id,
            input=tc.input,
            expected=tc.expected,
            hidden=tc.hidden,
        )
        if tc.order_number is not None:
            tc_kwargs["order_number"] = tc.order_number
        db.add(TestCase(**tc_kwargs))

    await db.commit()
    return {"slug": challenge.slug}


@router.patch("/challenges/{slug}", dependencies=[Depends(require_admin_key)])
async def update_challenge(slug: str, body: UpdateChallengeIn, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Challenge).where(Challenge.slug == slug))
    challenge = result.scalar_one_or_none()
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(challenge, field, value)

    await db.commit()
    return {"slug": challenge.slug}


@router.post("/challenges/{slug}/test-cases", status_code=201, dependencies=[Depends(require_admin_key)])
async def add_test_cases(slug: str, body: list[TestCaseIn], db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Challenge).where(Challenge.slug == slug))
    challenge = result.scalar_one_or_none()
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")

    for tc in body:
        tc_kwargs = dict(
            challenge_id=challenge.id,
            input=tc.input,
            expected=tc.expected,
            hidden=tc.hidden,
        )
        if tc.order_number is not None:
            tc_kwargs["order_number"] = tc.order_number
        db.add(TestCase(**tc_kwargs))

    await db.commit()
    return {"added": len(body)}
