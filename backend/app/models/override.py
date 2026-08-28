from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class ShiftOverride(Base):
    __tablename__ = "shift_overrides"

    override_id = Column(Integer, primary_key=True, autoincrement=True)
    work_date = Column(Date, nullable=False, index=True)
    team_id = Column(Integer, ForeignKey("teams.team_id"), nullable=False)
    shift_code = Column(String(10), ForeignKey("shifts.shift_code"), nullable=False)
    reason = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("work_date", "team_id", name="uk_date_team"),
    )

    team = relationship("Team")
    shift = relationship("Shift")
