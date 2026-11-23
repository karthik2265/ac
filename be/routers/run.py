from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from executor import run_submission
from routers.challenges import _challenges

router = APIRouter(prefix="/api/challenges", tags=["run"])


class RunRequest(BaseModel):
    code: str


@router.post("/{challenge_id}/run")
def run_challenge(challenge_id: str, body: RunRequest):
    challenge = _challenges.get(challenge_id)
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")

    raw_verdicts = run_submission(challenge, body.code)

    # Mask hidden test cases that passed — don't expose input/expected
    verdicts = []
    for raw, tc in zip(raw_verdicts, challenge.test_cases):
        if tc.hidden and raw.get("passed"):
            verdicts.append({"passed": True, "hidden": True})
        else:
            verdicts.append(raw)

    return verdicts
