from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.models import Challenge as ChallengeModel
from db.session import get_db
from executor import run_submission

router = APIRouter(prefix="/api/challenges", tags=["run"])


class RunRequest(BaseModel):
    code: str


@router.post("/{slug}/run")
async def run_challenge(slug: str, body: RunRequest, db: AsyncSession = Depends(get_db)):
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

    return verdicts
