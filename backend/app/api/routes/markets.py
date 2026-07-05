from fastapi import APIRouter, HTTPException, Query
from ...models import IndexResponse, SectorResponse
from ...services.market_catalog import filter_and_sort, market_rows
from ...services.market_service import INDEXES

router=APIRouter(prefix="/api",tags=["markets"])

@router.get("/indices/{code}",response_model=IndexResponse)
async def index(code:str,limit:int=Query(100,ge=1,le=100)):
    code=code.upper()
    if code not in INDEXES: raise HTTPException(404,"Endeks bulunamadı")
    rows=await market_rows(code)
    return IndexResponse(code=code,name={"XU030":"BIST 30","XU050":"BIST 50","XU100":"BIST 100"}[code],constituents=rows[:limit])

@router.get("/markets/{market}",response_model=SectorResponse)
async def stocks(market:str,sector:str="Tümü",offset:int=Query(0,ge=0),limit:int=Query(25,ge=1,le=100),sort_by:str="market_cap",order:str="desc"):
    rows=filter_and_sort(await market_rows(market),sector,sort_by,order)
    return SectorResponse(sector=sector,total=len(rows),offset=offset,items=rows[offset:offset+limit])

@router.get("/market-sectors/{market}",response_model=list[str])
async def sectors(market:str):
    return sorted({x.sector or "Diğer" for x in await market_rows(market)})
