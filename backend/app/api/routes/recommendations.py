from datetime import datetime, timezone
from fastapi import APIRouter, Query
from ...services.recommendation_service import quantitative_recommendations

router=APIRouter(prefix="/api/recommendations",tags=["recommendations"])
@router.get("")
async def recommendations(limit:int=Query(20,ge=1,le=50)):
    return {"methodology_version":"1.0","generated_at":datetime.now(timezone.utc).isoformat(),"disclaimer":"Kişisel yatırım tavsiyesi değildir; nicel ön eleme çalışmasıdır.","items":[x.model_dump() for x in await quantitative_recommendations(limit)]}
