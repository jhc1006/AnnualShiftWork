from fastapi import APIRouter
from app.api.v1.endpoints import schedule, stats, override, export

api_router = APIRouter()

api_router.include_router(schedule.router, prefix="/schedule", tags=["Schedule"])
api_router.include_router(stats.router, prefix="/stats", tags=["Stats"])
api_router.include_router(override.router, prefix="/override", tags=["Override"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
