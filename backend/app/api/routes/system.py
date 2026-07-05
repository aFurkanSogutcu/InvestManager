from datetime import datetime, timezone
from fastapi import APIRouter
from ...config import settings
from ...services.market_service import get_quote

router=APIRouter(prefix="/api",tags=["system"])
@router.get("/health")
async def health(): return {"status":"ok","data_mode":settings.market_data_mode}
@router.get("/fx")
async def fx():
    usd,eur=await get_quote("TRY=X"),await get_quote("EURTRY=X")
    return {"base":"TRY","rates":{"TRY":1,"USD":usd.price,"EUR":eur.price},"updated_at":datetime.now(timezone.utc).isoformat()}
