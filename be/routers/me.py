from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import TokenData, get_current_user
from db.models import Challenge, Completion
from db.session import get_db

router = APIRouter(tags=["me"])


class SolvedChallenge(BaseModel):
    slug: str
    title: str
    difficulty: str
    completed_at: datetime
    solution_code: str | None


class MeResponse(BaseModel):
    id: str
    username: str
    avatar_url: str | None
    total_points: int
    solved_slugs: list[str]
    solved_challenges: list[SolvedChallenge]


@router.get("/api/me", response_model=MeResponse)
async def get_me(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Challenge.slug, Challenge.title, Challenge.difficulty, Challenge.points, Completion.completed_at, Completion.solution_code)
        .join(Completion, Completion.challenge_id == Challenge.id)
        .where(Completion.user_id == current_user.sub)
        .order_by(Completion.completed_at.desc())
    )
    rows = result.all()

    return MeResponse(
        id=str(current_user.sub),
        username=current_user.username,
        avatar_url=current_user.avatar_url,
        total_points=sum(row.points for row in rows),
        solved_slugs=[row.slug for row in rows],
        solved_challenges=[
            SolvedChallenge(
                slug=row.slug,
                title=row.title,
                difficulty=row.difficulty,
                completed_at=row.completed_at,
                solution_code=row.solution_code,
            )
            for row in rows
        ],
    )
