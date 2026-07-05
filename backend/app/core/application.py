import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..config import settings
from ..api.routes import companies, content, dashboard, highlights, markets, recommendations, stocks, system
from ..services.weekly_service import friday_snapshot_worker

@asynccontextmanager
async def lifespan(_:FastAPI):
    task=asyncio.create_task(friday_snapshot_worker())
    yield
    task.cancel()

def create_app()->FastAPI:
    app=FastAPI(title=settings.app_name,version="0.3.0",lifespan=lifespan)
    app.add_middleware(CORSMiddleware,allow_origins=settings.origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
    for router in [system.router,dashboard.router,markets.router,companies.router,content.router,recommendations.router,stocks.router,highlights.router]: app.include_router(router)
    return app
