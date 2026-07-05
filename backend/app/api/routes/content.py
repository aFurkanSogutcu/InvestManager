from fastapi import APIRouter, Query
from ...models import NewsItem, SearchResult
from ...services.market_service import market_news, search_stocks

router=APIRouter(prefix="/api",tags=["content"])
@router.get("/news",response_model=list[NewsItem])
async def news(limit:int=Query(12,ge=1,le=30)): return await market_news(limit)
@router.get("/search",response_model=list[SearchResult])
async def search(q:str=Query(min_length=1,max_length=60)): return await search_stocks(q)
