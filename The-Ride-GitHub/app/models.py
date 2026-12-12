from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class Snapshot(BaseModel):
    model_config = ConfigDict(extra='forbid')
    chapter: int = Field(default=1, ge=1, le=3)
    checkpoint: float = Field(default=70, ge=0, le=100000)
    fuel: float = Field(default=85, ge=0, le=100)
    failures: int = Field(default=0, ge=0, le=10000)


class RunRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    id: str = Field(pattern=r'^[a-zA-Z0-9_-]{8,64}$')
    snapshot: Snapshot = Field(default_factory=Snapshot)
    fault: Literal['none', 'timeout_once', 'slow'] = 'none'


class Challenge(BaseModel):
    model_config = ConfigDict(extra='forbid')
    title: str = Field(min_length=1, max_length=80)
    narrative: str = Field(min_length=1, max_length=400)
    objective: str = Field(min_length=1, max_length=180)
    pace: Literal['gentle', 'steady']
    fuel_bonus: int = Field(ge=0, le=20)


class Decision(BaseModel):
    approved: bool


STEPS = ['memory', 'director', 'review', 'approval', 'commit']
