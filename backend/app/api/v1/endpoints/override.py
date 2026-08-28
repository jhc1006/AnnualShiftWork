from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.override import ShiftOverride
from app.models.shift import Shift
from app.models.team import Team
from app.schemas.override import OverrideCreate, OverrideUpdate, OverrideResponse

router = APIRouter()

@router.get("/", response_model=List[OverrideResponse])
def list_overrides(
    year: Optional[int] = Query(None, description="조회할 연도"),
    month: Optional[int] = Query(None, description="조회할 월"),
    team_id: Optional[int] = Query(None, description="조 ID"),
    db: Session = Depends(get_db)
):
    query = db.query(ShiftOverride)
    if year:
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
        if month:
            import calendar
            days = calendar.monthrange(year, month)[1]
            start_date = date(year, month, 1)
            end_date = date(year, month, days)
        query = query.filter(ShiftOverride.work_date >= start_date, ShiftOverride.work_date <= end_date)

    if team_id:
        query = query.filter(ShiftOverride.team_id == team_id)

    return query.order_by(ShiftOverride.work_date).all()

@router.post("/", response_model=OverrideResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_override(override_in: OverrideCreate, db: Session = Depends(get_db)):
    # 팀 유효성 체크
    team = db.query(Team).filter(Team.team_id == override_in.team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="존재하지 않는 팀입니다.")

    # 근무코드 유효성 체크
    shift = db.query(Shift).filter(Shift.shift_code == override_in.shift_code).first()
    if not shift:
        raise HTTPException(status_code=400, detail="유효하지 않은 근무 코드입니다.")

    existing = db.query(ShiftOverride).filter(
        ShiftOverride.work_date == override_in.work_date,
        ShiftOverride.team_id == override_in.team_id
    ).first()

    if existing:
        existing.shift_code = override_in.shift_code
        existing.reason = override_in.reason
        db.commit()
        db.refresh(existing)
        return existing

    new_override = ShiftOverride(
        work_date=override_in.work_date,
        team_id=override_in.team_id,
        shift_code=override_in.shift_code,
        reason=override_in.reason
    )
    db.add(new_override)
    db.commit()
    db.refresh(new_override)
    return new_override

@router.delete("/{override_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_override_by_id(override_id: int, db: Session = Depends(get_db)):
    existing = db.query(ShiftOverride).filter(ShiftOverride.override_id == override_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="해당 오버라이드 내역을 찾을 수 없습니다.")
    db.delete(existing)
    db.commit()
    return None

@router.delete("/by-date/{work_date}/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_override_by_date(work_date: date, team_id: int, db: Session = Depends(get_db)):
    existing = db.query(ShiftOverride).filter(
        ShiftOverride.work_date == work_date,
        ShiftOverride.team_id == team_id
    ).first()
    if not existing:
        raise HTTPException(status_code=404, detail="해당 날짜 및 조의 오버라이드 내역을 찾을 수 없습니다.")
    db.delete(existing)
    db.commit()
    return None
