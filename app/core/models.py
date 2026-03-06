from dataclasses import dataclass
from typing import Literal

EnergyPeak = Literal["morning", "afternoon", "evening", "night"]

@dataclass(frozen=True)
class Subject:
    name: str
    weight: float  # 0..1

@dataclass(frozen=True)
class BreakPolicy:
    mode: Literal["pomodoro", "custom"]
    focus_minutes: int
    break_minutes: int

@dataclass(frozen=True)
class PlanRequest:
    days_until_exam: int
    hours_per_day: float
    energy_peak: EnergyPeak
    break_policy: BreakPolicy
    subjects: list[Subject]

@dataclass(frozen=True)
class PlanBlock:
    day: int
    label: str          # subject name or "Break"
    start: str          # HH:MM
    duration_minutes: int

@dataclass(frozen=True)
class StudyPlan:
    total_days: int
    daily_hours: float
    blocks: list[PlanBlock]
    notes: list[str]
