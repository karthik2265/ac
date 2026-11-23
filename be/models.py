from typing import Literal
from pydantic import BaseModel


class TestCase(BaseModel):
    input: str
    expected: str
    hidden: bool


class Challenge(BaseModel):
    id: str
    title: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    description: str
    starter_code: str
    test_cases: list[TestCase]


class ChallengeSummary(BaseModel):
    id: str
    title: str
    difficulty: Literal["Easy", "Medium", "Hard"]
