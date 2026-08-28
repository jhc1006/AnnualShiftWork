from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Shift(Base):
    __tablename__ = "shifts"

    shift_code = Column(String(10), primary_key=True, index=True)
    shift_name = Column(String(30), nullable=False)
    start_time = Column(String(10), nullable=True)
    end_time = Column(String(10), nullable=True)
    bg_color = Column(String(10), nullable=False)
    text_color = Column(String(10), nullable=False)

class ShiftPattern(Base):
    __tablename__ = "shift_patterns"

    day_seq = Column(Integer, primary_key=True, index=True)
    shift_code = Column(String(10), ForeignKey("shifts.shift_code"), nullable=False)

    shift = relationship("Shift")
