from __future__ import annotations

from dataclasses import replace
from typing import Dict, List, Tuple

from app.core.models import PlanRequest, StudyPlan, PlanBlock

# Time windows per energy peak (simple defaults)
PEAK_WINDOWS = {
    "morning": ("08:00", "12:00"),
    "afternoon": ("12:00", "16:00"),
    "evening": ("16:00", "20:00"),
    "night": ("20:00", "23:30"),
}

def _to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)

def _to_hhmm(minutes: int) -> str:
    h = minutes // 60
    m = minutes % 60
    return f"{h:02d}:{m:02d}"

class HeuristicPlanner:
    """A deterministic heuristic planner:
    - Allocates daily focus blocks by subject weights.
    - Rotates subjects to avoid repetition.
    - Injects breaks based on break policy.
    - Schedules within a preferred energy window.
    """

    def build_plan(self, req: PlanRequest) -> StudyPlan:
        start_hhmm, _end_hhmm = PEAK_WINDOWS[req.energy_peak]
        day_start = _to_minutes(start_hhmm)

        focus = req.break_policy.focus_minutes
        brk = req.break_policy.break_minutes

        total_focus_minutes_per_day = int(req.hours_per_day * 60)
        if total_focus_minutes_per_day < focus:
            # Minimum one block per day
            total_focus_minutes_per_day = focus

        # Normalize weights safely
        weights = [max(0.0, s.weight) for s in req.subjects]
        ssum = sum(weights) or 1.0
        norm = [w / ssum for w in weights]

        # Compute target blocks per subject per day (rounded), then fix totals
        blocks_per_day = max(1, total_focus_minutes_per_day // focus)
        targets = [int(round(p * blocks_per_day)) for p in norm]

        # Fix rounding drift
        while sum(targets) < blocks_per_day:
            i = max(range(len(targets)), key=lambda k: norm[k] - (targets[k] / blocks_per_day))
            targets[i] += 1
        while sum(targets) > blocks_per_day:
            i = max(range(len(targets)), key=lambda k: targets[k] - norm[k] * blocks_per_day)
            if targets[i] > 0:
                targets[i] -= 1
            else:
                break

        # Build a daily subject rotation list (e.g., [Math, Phys, Math, Eng, ...])
        subject_queue: List[str] = []
        for subj, n in zip(req.subjects, targets):
            subject_queue.extend([subj.name] * n)

        # Avoid long runs of the same subject by interleaving
        subject_queue = _interleave(subject_queue)

        blocks: List[PlanBlock] = []
        notes = [
            "Schedule is generated deterministically using weighted priorities and fatigue-aware rotation.",
            f"Energy peak '{req.energy_peak}' uses window starting at {start_hhmm}.",
        ]

        for day in range(1, req.days_until_exam + 1):
            t = day_start
            # Slight ramp-up: earlier days focus more on heavy subjects; last 20% includes revision bias
            revision_bias = day > int(req.days_until_exam * 0.8)

            daily_queue = list(subject_queue)
            if revision_bias:
                notes.append("Last phase bias: includes more revision-style blocks for top-weight subjects.")
                daily_queue = _revision_shuffle(daily_queue, req)

            for idx in range(blocks_per_day):
                label = daily_queue[idx % len(daily_queue)] if daily_queue else "General"
                blocks.append(PlanBlock(day=day, label=label, start=_to_hhmm(t), duration_minutes=focus))
                t += focus
                if idx != blocks_per_day - 1:
                    blocks.append(PlanBlock(day=day, label="Break", start=_to_hhmm(t), duration_minutes=brk))
                    t += brk

        return StudyPlan(
            total_days=req.days_until_exam,
            daily_hours=req.hours_per_day,
            blocks=blocks,
            notes=_dedupe(notes),
        )

def _dedupe(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            out.append(x)
            seen.add(x)
    return out

def _interleave(seq: List[str]) -> List[str]:
    """Greedy interleaving to reduce adjacent duplicates."""
    if not seq:
        return seq
    counts: Dict[str, int] = {}
    for s in seq:
        counts[s] = counts.get(s, 0) + 1
    out: List[str] = []
    prev = None
    while sum(counts.values()) > 0:
        # Pick the highest remaining that's not prev; fallback to highest
        candidates: List[Tuple[str, int]] = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
        pick = None
        for k, v in candidates:
            if v <= 0:
                continue
            if k != prev:
                pick = k
                break
        if pick is None:
            pick = candidates[0][0]
        out.append(pick)
        counts[pick] -= 1
        prev = pick
    return out

def _revision_shuffle(queue: List[str], req: PlanRequest) -> List[str]:
    """In the final days, prioritize the top 1-2 subjects earlier in the sequence."""
    if not req.subjects:
        return queue
    ranked = sorted(req.subjects, key=lambda s: s.weight, reverse=True)
    top = [ranked[0].name] + ([ranked[1].name] if len(ranked) > 1 else [])
    # Stable: pull top subjects to front while keeping others order
    front = [x for x in queue if x in top]
    rest = [x for x in queue if x not in top]
    return front + rest
