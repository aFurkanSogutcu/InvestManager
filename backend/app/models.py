from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


Signal = Literal["AL", "TUT", "SAT"]


class StockQuote(BaseModel):
    symbol: str
    name: str
    price: float
    change_percent: float
    currency: str = "TRY"
    volume: int
    sparkline: list[float]
    market_cap: float | None = None
    pe_ratio: float | None = None
    pb_ratio: float | None = None
    revenue: float | None = None
    net_income: float | None = None
    roe: float | None = None
    debt_to_equity: float | None = None
    indices: list[str] = []
    logo_url: str | None = None
    week_change: float | None = None
    month_change: float | None = None
    sector: str | None = None


class Analysis(BaseModel):
    symbol: str
    score: int = Field(ge=0, le=100)
    signal: Signal
    risk: Literal["Düşük", "Orta", "Yüksek"]
    reasons: list[str]
    metrics: dict[str, float]


class WatchlistItem(BaseModel):
    quote: StockQuote
    analysis: Analysis


class AddStockRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=16)


class IpoItem(BaseModel):
    company: str
    symbol: str
    status: Literal["Yaklaşan", "Talep Toplama", "İşleme Başladı"]
    offer_price: float
    date: date
    score: int
    sector: str
    notes: list[str]
    shares_offered: int | None = None
    offer_size: float | None = None
    investors: int | None = None
    source_url: str | None = None


class MarketStat(BaseModel):
    label: str
    value: str
    change: float


class DashboardResponse(BaseModel):
    watchlist: list[WatchlistItem]
    ipos: list[IpoItem]
    market_stats: list[MarketStat]
    weekly_highlights: list[WatchlistItem] = []
    updated_at: str

class SearchResult(BaseModel):
    symbol: str
    name: str
    exchange: str

class IndexResponse(BaseModel):
    code: str
    name: str
    constituents: list[StockQuote]

class SectorResponse(BaseModel):
    sector: str
    total: int
    offset: int
    items: list[StockQuote]

class NewsItem(BaseModel):
    id: str
    title: str
    publisher: str
    url: str
    published_at: int
    thumbnail: str | None = None
    logo_url: str | None = None
    summary: str | None = None

class RecommendationItem(BaseModel):
    company: StockQuote
    score: int
    classification: str
    reasons: list[str]
    risks: list[str]
    metrics: dict[str, float | None]
