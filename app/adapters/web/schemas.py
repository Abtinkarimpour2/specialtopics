from pydantic import BaseModel, Field
from typing import Literal, List

EnergyPeak = Literal["morning", "afternoon", "evening", "night"]
Mode = Literal["pomodoro", "custom"]

class SubjectIn(BaseModel):
    name: str = Field(..., min_length=2, max_length=64)
    weight: float = Field(..., ge=0.0, le=1.0)

class BreakPolicyIn(BaseModel):
    mode: Mode = "pomodoro"
    focus_minutes: int = Field(default=25, ge=10, le=120)
    break_minutes: int = Field(default=5, ge=3, le=60)

class PlanIn(BaseModel):
    days_until_exam: int = Field(..., ge=1, le=365)
    hours_per_day: float = Field(..., ge=0.25, le=12.0)
    energy_peak: EnergyPeak = "evening"
    break_policy: BreakPolicyIn
    subjects: List[SubjectIn] = Field(..., min_length=1, max_length=12)

class BlockOut(BaseModel):
    day: int
    label: str
    start: str
    duration_minutes: int

class PlanOut(BaseModel):
    total_days: int
    daily_hours: float
    blocks: List[BlockOut]
    notes: List[str]


class PlanSummary(BaseModel):
    """Summary of a saved plan for list endpoint."""
    id: str
    created_at: str
    total_days: int
    daily_hours: float
    subject_names: List[str]


class PlanDetail(BaseModel):
    """Full plan with id and created_at (POST response and GET by id)."""
    id: str
    created_at: str
    total_days: int
    daily_hours: float
    blocks: List[BlockOut]
    notes: List[str]
