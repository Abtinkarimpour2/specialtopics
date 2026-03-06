from fastapi import FastAPI

from app.infra.logging import setup_json_logging
from app.infra.settings import settings
from app.adapters.web.middleware import AccessLogMiddleware
from app.adapters.web.routes import router

from app.usecases.create_plan import CreateStudyPlan
from app.adapters.planners.heuristic import HeuristicPlanner

setup_json_logging()

app = FastAPI(
    title="Study Coach Service",
    version="1.0.0",
    description="Cloud-ready intelligent microservice that generates personalized study plans.",
)

# Composition root wiring
planner = HeuristicPlanner()
usecase = CreateStudyPlan(planner=planner)
app.state.usecase = usecase

app.add_middleware(AccessLogMiddleware)
app.include_router(router)

@app.get("/")
def root():
    return {"service": settings.service_name, "docs": "/docs"}
