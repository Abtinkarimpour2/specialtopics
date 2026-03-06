from fastapi import APIRouter, Depends, Request, HTTPException
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

from app.adapters.web.schemas import PlanIn, PlanDetail, PlanSummary, BlockOut
from app.adapters.web.auth import api_key_guard
from app.adapters.web.ratelimit import check_rate
from app.adapters.web.metrics import PLANS_CREATED, BLOCKS_EMITTED
from app.core.models import Subject, BreakPolicy, PlanRequest
from app.usecases.create_plan import CreateStudyPlan
from app.infra.plan_store import plan_store

router = APIRouter()


@router.post("/v1/plan", response_model=PlanDetail)
def create_plan(request: Request, payload: PlanIn, api_key: str = Depends(api_key_guard)):
    check_rate(api_key)

    uc: CreateStudyPlan = request.app.state.usecase

    req = PlanRequest(
        days_until_exam=payload.days_until_exam,
        hours_per_day=payload.hours_per_day,
        energy_peak=payload.energy_peak,
        break_policy=BreakPolicy(
            mode=payload.break_policy.mode,
            focus_minutes=payload.break_policy.focus_minutes,
            break_minutes=payload.break_policy.break_minutes,
        ),
        subjects=[Subject(name=s.name, weight=s.weight) for s in payload.subjects],
    )

    plan = uc.execute(req)
    plan_id = plan_store.save(api_key, plan)
    stored = plan_store.get_by_id(plan_id, api_key)
    assert stored is not None

    PLANS_CREATED.inc()
    for b in plan.blocks:
        BLOCKS_EMITTED.labels(label=b.label).inc()

    return PlanDetail(
        id=stored.id,
        created_at=stored.created_at.isoformat(),
        total_days=plan.total_days,
        daily_hours=plan.daily_hours,
        blocks=[BlockOut(day=b.day, label=b.label, start=b.start, duration_minutes=b.duration_minutes) for b in plan.blocks],
        notes=plan.notes,
    )


@router.get("/v1/plans", response_model=list[PlanSummary])
def list_plans(api_key: str = Depends(api_key_guard)):
    """Return all plans created with this API key, newest first."""
    summaries = plan_store.list_by_api_key(api_key)
    return [PlanSummary(**s) for s in summaries]


@router.get("/v1/plans/{plan_id}", response_model=PlanDetail)
def get_plan(plan_id: str, api_key: str = Depends(api_key_guard)):
    """Return a single plan by id. Returns 404 if not found or not owned by this API key."""
    stored = plan_store.get_by_id(plan_id, api_key)
    if stored is None:
        raise HTTPException(status_code=404, detail="Plan not found.")
    plan = stored.plan
    return PlanDetail(
        id=stored.id,
        created_at=stored.created_at.isoformat(),
        total_days=plan.total_days,
        daily_hours=plan.daily_hours,
        blocks=[BlockOut(day=b.day, label=b.label, start=b.start, duration_minutes=b.duration_minutes) for b in plan.blocks],
        notes=plan.notes,
    )

@router.get("/health/live")
def live():
    return {"status": "live"}

@router.get("/health/ready")
def ready():
    return {"status": "ready"}

@router.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
