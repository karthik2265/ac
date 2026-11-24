from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from auth import TokenData, get_current_user
from db.models import Challenge, Completion
from db.session import get_db

router = APIRouter(tags=["me"])


class MeResponse(BaseModel):
    id: str
    username: str
    avatar_url: str | None
    total_points: int
    solved_slugs: list[str]


@router.get("/api/me", response_model=MeResponse)
async def get_me(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Challenge.slug, func.sum(Challenge.points).label("points"))
        .join(Completion, Completion.challenge_id == Challenge.id)
        .where(Completion.user_id == current_user.sub)
        .group_by(Challenge.slug)
    )
    rows = result.all()

    solved_slugs = [row.slug for row in rows]
    total_points = sum(row.points for row in rows)

    return MeResponse(
        id=str(current_user.sub),
        username=current_user.username,
        avatar_url=current_user.avatar_url,
        total_points=total_points,
        solved_slugs=solved_slugs,
    )
