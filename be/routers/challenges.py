from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import TokenData, get_optional_user
from db.models import Challenge as ChallengeModel, Completion
from db.session import get_db

router = APIRouter(prefix="/api/challenges", tags=["challenges"])


class TestCaseOut(BaseModel):
    input: str
    expected: str
    hidden: bool


class ChallengeOut(BaseModel):
    slug: str
    title: str
    difficulty: str
    description: str
    starter_code: str
    test_cases: list[TestCaseOut]


class ChallengeSummaryOut(BaseModel):
    slug: str
    title: str
    difficulty: str
    solved: bool


@router.get("", response_model=list[ChallengeSummaryOut])
async def list_challenges(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData | None = Depends(get_optional_user),
):
    challenges = (await db.execute(
        select(ChallengeModel).order_by(ChallengeModel.order_number)
    )).scalars().all()

    solved_ids: set = set()
    if current_user:
        rows = await db.execute(
            select(Completion.challenge_id).where(Completion.user_id == current_user.sub)
        )
        solved_ids = {r for r in rows.scalars()}

    return [
        ChallengeSummaryOut(slug=c.slug, title=c.title, difficulty=c.difficulty, solved=c.id in solved_ids)
        for c in challenges
    ]


@router.get("/{slug}", response_model=ChallengeOut)
async def get_challenge(slug: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ChallengeModel)
        .where(ChallengeModel.slug == slug)
        .options(selectinload(ChallengeModel.test_cases))
    )
    challenge = result.scalar_one_or_none()
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")

    visible_tcs = [
        TestCaseOut(input=tc.input, expected=tc.expected, hidden=tc.hidden)
        for tc in challenge.test_cases
        if not tc.hidden
    ]
    return ChallengeOut(
        slug=challenge.slug,
        title=challenge.title,
        difficulty=challenge.difficulty,
        description=challenge.description,
        starter_code=challenge.starter_code,
        test_cases=visible_tcs,
    )
