from fastapi import APIRouter
from ...services.weekly_service import weekly_service

router = APIRouter(prefix="/api/highlights", tags=["highlights"])

@router.get("/weekly")
async def weekly_highlights():
    return await weekly_service.get()

@router.post("/weekly/refresh", include_in_schema=False)
async def refresh_weekly_highlights():
    return await weekly_service.refresh()
