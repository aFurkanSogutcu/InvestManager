from fastapi import APIRouter, HTTPException
from ...models import StockQuote
from ...providers.yahoo_provider import PERIODS, price_history
from ...services.market_service import normalize_symbol, scan_bist

router=APIRouter(prefix="/api/companies",tags=["companies"])

@router.get("/{symbol}/history")
async def history(symbol:str,period:str="1ay"):
    if period not in PERIODS: raise HTTPException(400,"Geçersiz zaman aralığı")
    ticker=normalize_symbol(symbol)
    try: return {"symbol":ticker,"period":period,"points":await price_history(ticker,period)}
    except Exception as exc: raise HTTPException(502,"Fiyat geçmişi alınamadı") from exc

@router.get("/{symbol}",response_model=StockQuote)
async def detail(symbol:str):
    needle=symbol.upper().replace(".IS","")
    company=next((x for x in await scan_bist() if x.symbol.replace('.IS','')==needle),None)
    if not company: raise HTTPException(404,"Şirket bulunamadı")
    return company
