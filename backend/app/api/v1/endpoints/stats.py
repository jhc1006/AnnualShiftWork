from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.schedule import YearStatsResponse
from app.services.schedule_service import get_year_stats

router = APIRouter()

@router.get("/year/{year}", response_model=YearStatsResponse)
def read_year_stats(year: int, db: Session = Depends(get_db)):
    """
    특정 연도의 조별 근무 통계(A/B/C/휴무 일수, 총 근무일, 근무시간 등)를 반환합니다.
    """
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="유효한 연도를 입력하세요.")
    return get_year_stats(year, db)
