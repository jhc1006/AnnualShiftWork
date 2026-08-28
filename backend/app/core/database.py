import os
from sqlalchemy import create_engine, select
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    from app.models.team import Team
    from app.models.shift import Shift, ShiftPattern
    from app.models.override import ShiftOverride

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        # Check if teams are initialized
        if db.query(Team).count() == 0:
            teams = [
                Team(team_id=1, team_name="1조", pattern_offset=0),
                Team(team_id=2, team_name="2조", pattern_offset=8),
                Team(team_id=3, team_name="3조", pattern_offset=16),
                Team(team_id=4, team_name="4조", pattern_offset=22),
            ]
            db.add_all(teams)

        # Check if shifts are initialized
        if db.query(Shift).count() == 0:
            shifts = [
                Shift(shift_code="A", shift_name="주간 (Day)", start_time="07:00:00", end_time="15:00:00", bg_color="#FEF3C7", text_color="#92400E"),
                Shift(shift_code="B", shift_name="야간 (Swing)", start_time="15:00:00", end_time="23:00:00", bg_color="#E0F2FE", text_color="#0369A1"),
                Shift(shift_code="C", shift_name="새벽 (Night)", start_time="23:00:00", end_time="07:00:00", bg_color="#EDE9FE", text_color="#6D28D9"),
                Shift(shift_code="휴", shift_name="휴무 (Off)", start_time=None, end_time=None, bg_color="#F1F5F9", text_color="#64748B"),
            ]
            db.add_all(shifts)

        # Check if shift patterns are initialized (24일 주기)
        if db.query(ShiftPattern).count() == 0:
            pattern = (
                ['A'] * 6 + ['휴'] * 2 +
                ['B'] * 6 + ['휴'] * 2 +
                ['C'] * 6 + ['휴'] * 2
            )
            patterns = [
                ShiftPattern(day_seq=i, shift_code=code)
                for i, code in enumerate(pattern)
            ]
            db.add_all(patterns)

        db.commit()
