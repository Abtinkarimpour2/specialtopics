"""
In-memory store for study plans. Keyed by API key so each client sees only their plans.
Can be replaced with a DB adapter later without changing the API.
"""
import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, field

from app.core.models import StudyPlan


@dataclass
class StoredPlan:
    id: str
    api_key: str
    created_at: datetime
    plan: StudyPlan


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


class PlanStore:
    """In-memory plan store. Thread-safe for single-process use."""

    def __init__(self) -> None:
        self._plans: dict[str, StoredPlan] = {}

    def save(self, api_key: str, plan: StudyPlan) -> str:
        plan_id = str(uuid.uuid4())
        self._plans[plan_id] = StoredPlan(
            id=plan_id,
            api_key=api_key,
            created_at=_now_utc(),
            plan=plan,
        )
        return plan_id

    def list_by_api_key(self, api_key: str) -> list[dict]:
        """Return list of plan summaries for this API key (newest first)."""
        records = [p for p in self._plans.values() if p.api_key == api_key]
        records.sort(key=lambda p: p.created_at, reverse=True)
        out = []
        for p in records:
            subject_names = sorted(
                {b.label for b in p.plan.blocks if b.label != "Break"}
            )
            out.append({
                "id": p.id,
                "created_at": p.created_at.isoformat(),
                "total_days": p.plan.total_days,
                "daily_hours": p.plan.daily_hours,
                "subject_names": subject_names,
            })
        return out

    def get_by_id(self, plan_id: str, api_key: str) -> StoredPlan | None:
        """Return stored plan if it exists and belongs to this API key."""
        p = self._plans.get(plan_id)
        if p is None or p.api_key != api_key:
            return None
        return p


# Single process-wide store (no DB yet)
plan_store = PlanStore()
