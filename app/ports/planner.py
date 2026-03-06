from abc import ABC, abstractmethod
from app.core.models import PlanRequest, StudyPlan

class PlannerPort(ABC):
    @abstractmethod
    def build_plan(self, req: PlanRequest) -> StudyPlan:
        raise NotImplementedError
