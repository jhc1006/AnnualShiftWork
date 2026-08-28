from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.schedule import YearScheduleResponse, MonthScheduleResponse
from app.services.schedule_service import get_year_schedule, get_month_schedule

router = APIRouter()

@router.get("/year/{year}", response_model=YearScheduleResponse)
def read_year_schedule(year: int, db: Session = Depends(get_db)):
    """
    특정 연도(1~12월)의 4개 조 일자별 근무표와 근무 유형 정보를 반환합니다.
    """
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="유효한 연도를 입력하세요 (2000~2100).")
    return get_year_schedule(year, db)

@router.get("/month/{year}/{month}", response_model=MonthScheduleResponse)
def read_month_schedule(year: int, month: int, db: Session = Depends(get_db)):
    """
    특정 연월의 4개 조 일자별 근무표를 반환합니다.
    """
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="유효한 월을 입력하세요 (1~12).")
    return get_month_schedule(year, month, db)
