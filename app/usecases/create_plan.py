from app.core.models import PlanRequest, StudyPlan
from app.ports.planner import PlannerPort

class CreateStudyPlan:
    def __init__(self, planner: PlannerPort):
        self.planner = planner

    def execute(self, req: PlanRequest) -> StudyPlan:
        return self.planner.build_plan(req)
