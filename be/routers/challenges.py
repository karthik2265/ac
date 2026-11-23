import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from models import Challenge, ChallengeSummary

router = APIRouter(prefix="/api/challenges", tags=["challenges"])

_CHALLENGES_DIR = Path(__file__).parent.parent / "challenges"


def _load() -> dict[str, Challenge]:
    result = {}
    for path in sorted(_CHALLENGES_DIR.glob("*.json")):
        data = json.loads(path.read_text())
        result[data["id"]] = Challenge(**data)
    return result


_challenges: dict[str, Challenge] = _load()


@router.get("", response_model=list[ChallengeSummary])
def list_challenges():
    return [
        ChallengeSummary(id=c.id, title=c.title, difficulty=c.difficulty)
        for c in _challenges.values()
    ]


@router.get("/{challenge_id}", response_model=Challenge)
def get_challenge(challenge_id: str):
    challenge = _challenges.get(challenge_id)
    if challenge is None:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return challenge.model_copy(
        update={"test_cases": [tc for tc in challenge.test_cases if not tc.hidden]}
    )
