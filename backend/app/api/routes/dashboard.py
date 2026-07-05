from fastapi import APIRouter, Query
from ...models import DashboardResponse
from ...services.market_service import dashboard, normalize_symbol

router=APIRouter(prefix="/api",tags=["dashboard"])
DEFAULT_SYMBOLS=["THYAO.IS","ASELS.IS","TUPRS.IS","KCHOL.IS"]

@router.get("/dashboard",response_model=DashboardResponse)
async def get_dashboard(symbols:str=Query(default=",".join(DEFAULT_SYMBOLS))):
    selected=[normalize_symbol(x) for x in symbols.split(",") if x.strip()]
    return DashboardResponse(**await dashboard(selected[:12]))
