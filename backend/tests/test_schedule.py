from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, init_db
from app.services.schedule_service import (
    get_shift_for_date, get_month_schedule, get_year_schedule, get_year_stats
)
from app.models.override import ShiftOverride
from app.models.team import Team
from app.models.shift import Shift, ShiftPattern
from app.services.export_service import generate_excel_schedule

def test_initial_offsets_and_cycle():
    # 2026-01-01 위상 검증
    # 1조: Day 0 -> A
    # 2조: Day 8 -> B
    # 3조: Day 16 -> C
    # 4조: Day 22 -> 휴
    overrides_map = {}
    shift1, _, _ = get_shift_for_date(date(2026, 1, 1), 1, overrides_map)
    shift2, _, _ = get_shift_for_date(date(2026, 1, 1), 2, overrides_map)
    shift3, _, _ = get_shift_for_date(date(2026, 1, 1), 3, overrides_map)
    shift4, _, _ = get_shift_for_date(date(2026, 1, 1), 4, overrides_map)

    assert shift1 == 'A', f"Expected A, got {shift1}"
    assert shift2 == 'B', f"Expected B, got {shift2}"
    assert shift3 == 'C', f"Expected C, got {shift3}"
    assert shift4 == '휴', f"Expected 휴, got {shift4}"

    # 4조의 경우 Day 22이므로, 2일 뒤인 2026-01-03에는 Day 24 -> 0 -> A로 시작해야 함
    shift4_day3, _, _ = get_shift_for_date(date(2026, 1, 3), 4, overrides_map)
    assert shift4_day3 == 'A', f"Expected A for team 4 on Jan 3, got {shift4_day3}"

    # 24일 뒤 (2026-01-25)에는 동일한 근무로 복귀해야 함
    shift1_day25, _, _ = get_shift_for_date(date(2026, 1, 25), 1, overrides_map)
    assert shift1_day25 == 'A', f"Expected A on day 25, got {shift1_day25}"

def test_full_schedule_generation_and_excel(tmp_path):
    test_db_url = f"sqlite:///{tmp_path}/test.db"
    engine = create_engine(test_db_url)
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    with Session() as db:
        # DB 마스터 데이터 추가
        teams = [
            Team(team_id=1, team_name="1조", pattern_offset=0),
            Team(team_id=2, team_name="2조", pattern_offset=8),
            Team(team_id=3, team_name="3조", pattern_offset=16),
            Team(team_id=4, team_name="4조", pattern_offset=22),
        ]
        db.add_all(teams)
        db.commit()

        # 연간 스케줄 생성
        year_res = get_year_schedule(2026, db)
        assert len(year_res.months) == 12
        assert year_res.months[0].month == 1
        assert len(year_res.months[0].teams) == 4
        assert year_res.months[0].teams[0].shifts[0] == 'A'

        # 통계 생성
        stats_res = get_year_stats(2026, db)
        assert len(stats_res.stats) == 4
        # 2026년은 365일
        assert stats_res.stats[0].total_days == 365

        # 엑셀 파일 생성
        excel_buf = generate_excel_schedule(2026, db)
        assert excel_buf.getbuffer().nbytes > 0
