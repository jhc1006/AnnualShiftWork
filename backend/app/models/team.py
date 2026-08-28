from sqlalchemy import Column, Integer, String
from app.core.database import Base

class Team(Base):
    __tablename__ = "teams"

    team_id = Column(Integer, primary_key=True, index=True)
    team_name = Column(String(20), nullable=False)
    pattern_offset = Column(Integer, nullable=False, default=0)
