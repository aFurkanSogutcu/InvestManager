from fastapi import APIRouter, HTTPException
from ...models import AddStockRequest, Analysis, IpoItem, StockQuote
from ...services.market_service import analyze, get_quote, ipo_list

router=APIRouter(prefix="/api",tags=["stocks"])
@router.get("/stocks/{symbol}",response_model=StockQuote)
async def quote(symbol:str):
    try: return await get_quote(symbol)
    except Exception as exc: raise HTTPException(404,"Sembol bulunamadı") from exc
@router.post("/analyze",response_model=Analysis)
async def analyze_stock(payload:AddStockRequest): return analyze(await get_quote(payload.symbol))
@router.get("/ipos",response_model=list[IpoItem])
async def ipos(): return ipo_list()
