import calendar
from datetime import date, timedelta
from typing import List, Dict, Tuple, Optional, Any
from sqlalchemy.orm import Session

from app.models.team import Team
from app.models.shift import Shift, ShiftPattern
from app.models.override import ShiftOverride
from app.schemas.schedule import (
    DayShift, TeamMonthSchedule, MonthScheduleResponse,
    YearScheduleResponse, ShiftInfo, TeamStats, YearStatsResponse
)

ANCHOR_DATE = date(2026, 1, 1)

CYCLE_PATTERN = (
    ['A'] * 6 + ['휴'] * 2 +
    ['B'] * 6 + ['휴'] * 2 +
    ['C'] * 6 + ['휴'] * 2
)  # Length: 24

TEAM_OFFSETS = {
    1: 0,
    2: 8,
    3: 16,
    4: 22
}

WEEKDAYS_KR = ['월', '화', '수', '목', '금', '토', '일']

def get_shift_for_date(target_date: date, team_id: int, overrides_map: Dict[Tuple[str, int], ShiftOverride]) -> Tuple[str, bool, Optional[str]]:
    """
    주어진 날짜와 조에 대해 (shift_code, is_override, reason)을 반환합니다.
    """
    date_str = target_date.isoformat()
    key = (date_str, team_id)
    if key in overrides_map:
        override = overrides_map[key]
        return override.shift_code, True, override.reason

    delta_days = (target_date - ANCHOR_DATE).days
    offset = TEAM_OFFSETS.get(team_id, 0)
    cycle_idx = (delta_days + offset) % 24
    if cycle_idx < 0:
        cycle_idx += 24
    return CYCLE_PATTERN[cycle_idx], False, None

def get_overrides_map(db: Session, start_date: date, end_date: date) -> Dict[Tuple[str, int], ShiftOverride]:
    overrides = db.query(ShiftOverride).filter(
        ShiftOverride.work_date >= start_date,
        ShiftOverride.work_date <= end_date
    ).all()
    return {(o.work_date.isoformat(), o.team_id): o for o in overrides}

def get_shift_types_map(db: Session) -> Dict[str, ShiftInfo]:
    shifts = db.query(Shift).all()
    if not shifts:
        return {
            "A": ShiftInfo(shift_code="A", shift_name="주간 (Day)", start_time="07:00:00", end_time="15:00:00", bg_color="#FEF3C7", text_color="#92400E"),
            "B": ShiftInfo(shift_code="B", shift_name="야간 (Swing)", start_time="15:00:00", end_time="23:00:00", bg_color="#E0F2FE", text_color="#0369A1"),
            "C": ShiftInfo(shift_code="C", shift_name="새벽 (Night)", start_time="23:00:00", end_time="07:00:00", bg_color="#EDE9FE", text_color="#6D28D9"),
            "휴": ShiftInfo(shift_code="휴", shift_name="휴무 (Off)", start_time=None, end_time=None, bg_color="#F1F5F9", text_color="#64748B"),
        }
    return {
        s.shift_code: ShiftInfo(
            shift_code=s.shift_code,
            shift_name=s.shift_name,
            start_time=s.start_time,
            end_time=s.end_time,
            bg_color=s.bg_color,
            text_color=s.text_color
        )
        for s in shifts
    }

def get_month_schedule(year: int, month: int, db: Session) -> MonthScheduleResponse:
    days_in_month = calendar.monthrange(year, month)[1]
    start_date = date(year, month, 1)
    end_date = date(year, month, days_in_month)

    overrides_map = get_overrides_map(db, start_date, end_date)
    teams = db.query(Team).order_by(Team.team_id).all()
    if not teams:
        teams = [
            Team(team_id=1, team_name="1조", pattern_offset=0),
            Team(team_id=2, team_name="2조", pattern_offset=8),
            Team(team_id=3, team_name="3조", pattern_offset=16),
            Team(team_id=4, team_name="4조", pattern_offset=22),
        ]

    team_schedules: List[TeamMonthSchedule] = []

    for team in teams:
        shifts_list: List[str] = []
        details_list: List[DayShift] = []

        for day in range(1, days_in_month + 1):
            cur_date = date(year, month, day)
            weekday_idx = cur_date.weekday() # 0: Mon, 5: Sat, 6: Sun
            weekday_kr = WEEKDAYS_KR[weekday_idx]
            is_weekend = 'sat' if weekday_idx == 5 else ('sun' if weekday_idx == 6 else None)

            shift_code, is_override, reason = get_shift_for_date(cur_date, team.team_id, overrides_map)
            shifts_list.append(shift_code)
            details_list.append(DayShift(
                day=day,
                date=cur_date.isoformat(),
                weekday=weekday_kr,
                is_weekend=is_weekend,
                shift_code=shift_code,
                is_override=is_override,
                reason=reason
            ))

        team_schedules.append(TeamMonthSchedule(
            team_id=team.team_id,
            team_name=team.team_name,
            shifts=shifts_list,
            details=details_list
        ))

    return MonthScheduleResponse(
        year=year,
        month=month,
        days_in_month=days_in_month,
        teams=team_schedules
    )

def get_year_schedule(year: int, db: Session) -> YearScheduleResponse:
    months: List[MonthScheduleResponse] = []
    for m in range(1, 13):
        months.append(get_month_schedule(year, m, db))

    shift_types = get_shift_types_map(db)
    return YearScheduleResponse(
        year=year,
        months=months,
        shift_types=shift_types
    )

def get_year_stats(year: int, db: Session) -> YearStatsResponse:
    year_schedule = get_year_schedule(year, db)
    teams_stats_map: Dict[int, Dict[str, Any]] = {
        1: {"name": "1조", "a": 0, "b": 0, "c": 0, "off": 0, "total_days": 0, "overrides": 0},
        2: {"name": "2조", "a": 0, "b": 0, "c": 0, "off": 0, "total_days": 0, "overrides": 0},
        3: {"name": "3조", "a": 0, "b": 0, "c": 0, "off": 0, "total_days": 0, "overrides": 0},
        4: {"name": "4조", "a": 0, "b": 0, "c": 0, "off": 0, "total_days": 0, "overrides": 0},
    }

    for month_data in year_schedule.months:
        for team_data in month_data.teams:
            stat = teams_stats_map[team_data.team_id]
            stat["name"] = team_data.team_name
            for d in team_data.details:
                stat["total_days"] += 1
                if d.shift_code == "A":
                    stat["a"] += 1
                elif d.shift_code == "B":
                    stat["b"] += 1
                elif d.shift_code == "C":
                    stat["c"] += 1
                else:
                    stat["off"] += 1

                if d.is_override:
                    stat["overrides"] += 1

    result: List[TeamStats] = []
    for team_id in sorted(teams_stats_map.keys()):
        s = teams_stats_map[team_id]
        work_days = s["a"] + s["b"] + s["c"]
        result.append(TeamStats(
            team_id=team_id,
            team_name=s["name"],
            total_days=s["total_days"],
            shift_a_days=s["a"],
            shift_b_days=s["b"],
            shift_c_days=s["c"],
            off_days=s["off"],
            total_work_days=work_days,
            total_work_hours=work_days * 8.0,
            override_count=s["overrides"]
        ))

    return YearStatsResponse(year=year, stats=result)
