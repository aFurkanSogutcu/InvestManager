from fastapi import HTTPException
from ..models import StockQuote
from .market_service import INDEXES, scan_bist, scan_us

SORTABLE_FIELDS={"symbol","name","price","change_percent","volume","market_cap","pe_ratio","pb_ratio","sector","revenue","net_income","roe","debt_to_equity"}

async def market_rows(market: str) -> list[StockQuote]:
    market=market.upper()
    if market=="XUTUM": return await scan_bist()
    if market in INDEXES: return [x for x in await scan_bist() if market in x.indices]
    if market=="NASDAQ": return await scan_us("NASDAQ")
    if market=="SP500": return (await scan_us("NASDAQ"))+(await scan_us("NYSE"))
    raise HTTPException(404,"Piyasa bulunamadı")

def filter_and_sort(rows:list[StockQuote],sector:str,sort_by:str,order:str)->list[StockQuote]:
    if sector!="Tümü": rows=[x for x in rows if (x.sector or "Diğer")==sector]
    field=sort_by if sort_by in SORTABLE_FIELDS else "market_cap"
    valued=[x for x in rows if getattr(x,field,None) is not None]
    missing=[x for x in rows if getattr(x,field,None) is None]
    return sorted(valued,key=lambda x:getattr(x,field),reverse=order!="asc")+missing
