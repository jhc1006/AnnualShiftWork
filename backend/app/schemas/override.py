from datetime import date
from typing import Optional
from pydantic import BaseModel, Field

class OverrideCreate(BaseModel):
    work_date: date
    team_id: int = Field(..., ge=1, le=4)
    shift_code: str
    reason: Optional[str] = None

class OverrideUpdate(BaseModel):
    shift_code: str
    reason: Optional[str] = None

class OverrideResponse(BaseModel):
    override_id: int
    work_date: date
    team_id: int
    shift_code: str
    reason: Optional[str] = None

    class Config:
        from_attributes = True
