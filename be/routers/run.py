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
    hidden_failure_shown = False
    for raw, tc in zip(raw_verdicts, challenge.test_cases):
        if not tc.hidden:
            verdicts.append({**raw, "input": tc.input})
        elif raw.get("passed"):
            verdicts.append({"passed": True, "hidden": True})
        elif not hidden_failure_shown:
            verdicts.append({**raw, "input": tc.input})
            hidden_failure_shown = True
        else:
            verdicts.append({"passed": False, "hidden": True})

    return verdicts
