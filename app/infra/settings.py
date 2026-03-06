import os
from pydantic import BaseModel

class Settings(BaseModel):
    service_name: str = "study-coach-service"
    api_key: str = os.getenv("API_KEY", "dev-key")
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "90"))

settings = Settings()
