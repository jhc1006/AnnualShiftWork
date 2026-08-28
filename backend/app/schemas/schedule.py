from datetime import date
from typing import List, Optional, Dict
from pydantic import BaseModel

class ShiftInfo(BaseModel):
    shift_code: str
    shift_name: str
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    bg_color: str
    text_color: str

class DayShift(BaseModel):
    day: int
    date: str
    weekday: str
    is_weekend: Optional[str] = None  # 'sat' | 'sun' | None
    shift_code: str
    is_override: bool = False
    reason: Optional[str] = None

class TeamMonthSchedule(BaseModel):
    team_id: int
    team_name: str
    shifts: List[str]  # 1일 ~ 말일 근무코드
    details: List[DayShift]

class MonthScheduleResponse(BaseModel):
    year: int
    month: int
    days_in_month: int
    teams: List[TeamMonthSchedule]

class YearScheduleResponse(BaseModel):
    year: int
    months: List[MonthScheduleResponse]
    shift_types: Dict[str, ShiftInfo]

class TeamStats(BaseModel):
    team_id: int
    team_name: str
    total_days: int
    shift_a_days: int
    shift_b_days: int
    shift_c_days: int
    off_days: int
    total_work_days: int
    total_work_hours: float
    override_count: int

class YearStatsResponse(BaseModel):
    year: int
    stats: List[TeamStats]
