from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import TokenData, get_optional_user
from db.models import Challenge as ChallengeModel, Completion
from db.session import get_db
from executor import run_submission

router = APIRouter(prefix="/api/challenges", tags=["run"])


class RunRequest(BaseModel):
    code: str


@router.post("/{slug}/run")
async def run_challenge(
    slug: str,
    body: RunRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData | None = Depends(get_optional_user),
):
    result = await db.execute(
        select(ChallengeModel)
        .where(ChallengeModel.slug == slug)
        .options(selectinload(ChallengeModel.test_cases))
    )
    challenge = result.scalar_one_or_none()
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")

    raw_verdicts = run_submission(challenge, body.code)

    verdicts = []
    hidden_failure_shown = False
    for raw, tc in zip(raw_verdicts, challenge.test_cases):
        if not tc.hidden:
            verdicts.append(raw)
        elif raw.get("passed"):
            verdicts.append({"passed": True, "hidden": True})
        elif not hidden_failure_shown:
            verdicts.append(raw)
            hidden_failure_shown = True
        else:
            verdicts.append({"passed": False, "hidden": True})

    all_passed = all(v.get("passed") for v in verdicts)
    completion = None

    if all_passed and current_user:
        existing = await db.execute(
            select(Completion).where(
                Completion.user_id == current_user.sub,
                Completion.challenge_id == challenge.id,
            )
        )
        existing_completion = existing.scalar_one_or_none()

        if existing_completion is None:
            db.add(Completion(user_id=current_user.sub, challenge_id=challenge.id, solution_code=body.code))
            await db.commit()
            completion = {"points_earned": challenge.points, "is_new": True}
        else:
            completion = {"points_earned": challenge.points, "is_new": False}

    return {"verdicts": verdicts, "completion": completion}
