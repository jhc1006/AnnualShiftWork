import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "4조 3교대 (6근 2휴) 연간 근무표 시스템"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./shift_schedule.db")

settings = Settings()
