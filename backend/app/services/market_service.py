import asyncio
import hashlib
import math
import time
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
import re
from datetime import date, datetime, timedelta, timezone

import httpx

from ..config import settings
from ..models import Analysis, IpoItem, MarketStat, NewsItem, SearchResult, StockQuote, WatchlistItem

BIST30 = "AKBNK ASELS BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KOZAL KRDMD PETKM PGSUS SAHOL SASA SISE TCELL THYAO TOASO TUPRS YKBNK ASTOR HEKTS OYAKC MGROS TTKOM ULKER AEFES".split()
BIST50 = BIST30 + "ALARK ARCLK BRSAN BTCIM CIMSA DOAS DOHOL EGEEN ENERY ISMEN KONTR MAVI MPARK PASEU TAVHL TKFEN TSKB TURSG VAKBN VESTL".split()
BIST100 = BIST50 + "AGHOL AHGAZ AKSA AKSEN ANSGR BERA BINHO BJKAS CANTE CCOLA CLEBI CWENE DSTKF ECILC ENJSA ESEN EUPWR GESAN GLYHO GWIND HALKB IPEKE IZENR KARSN KAYSE KLRHO KONYA KOZAA MIATK ODAS OTKAR QUAGR REEDR SKBNK SMRTG SOKM TABGD TATEN TMSN TRGYO TTRAK TUKAS VESBE YEOTK ZOREN AKFGY AKFYE BRYAT GENIL KCAER".split()
INDEXES = {"XU030": BIST30, "XU050": BIST50, "XU100": BIST100}
_scan_cache: tuple[float, list[StockQuote]] = (0, [])


STOCK_NAMES = {
    "THYAO.IS": "Türk Hava Yolları",
    "ASELS.IS": "Aselsan",
    "TUPRS.IS": "Tüpraş",
    "KCHOL.IS": "Koç Holding",
    "SISE.IS": "Şişecam",
    "NVDA": "NVIDIA",
    "AAPL": "Apple",
}


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if "." not in value and not any(x in value for x in "=^-") and value not in {"AAPL", "NVDA", "MSFT", "GOOGL", "AMZN"}:
        value += ".IS"
    return value


def _seed(symbol: str) -> int:
    return int(hashlib.sha256(symbol.encode()).hexdigest()[:8], 16)


def demo_quote(symbol: str) -> StockQuote:
    seed = _seed(symbol)
    base = 45 + seed % 280
    points = [
        round(base + math.sin((i + seed % 7) / 2.8) * 5 + i * ((seed % 9) - 3) / 25, 2)
        for i in range(24)
    ]
    change = round((points[-1] / points[-2] - 1) * 100, 2)
    return StockQuote(
        symbol=symbol,
        name=STOCK_NAMES.get(symbol, symbol.replace(".IS", "")),
        price=points[-1],
        change_percent=change,
        currency="TRY" if symbol.endswith(".IS") else "USD",
        volume=1_000_000 + seed % 24_000_000,
        sparkline=points,
    )


async def live_quote(symbol: str) -> StockQuote:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    params = {"range": "1mo", "interval": "1d"}
    async with httpx.AsyncClient(timeout=8) as client:
        response = await client.get(url, params=params, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
    result = response.json()["chart"]["result"][0]
    meta = result["meta"]
    closes = [round(x, 2) for x in result["indicators"]["quote"][0]["close"] if x is not None]
    previous = meta.get("chartPreviousClose") or closes[-2]
    return StockQuote(
        symbol=symbol,
        name=meta.get("longName") or STOCK_NAMES.get(symbol, symbol),
        price=round(closes[-1], 2),
        change_percent=round((closes[-1] / previous - 1) * 100, 2),
        currency=meta.get("currency", "TRY"),
        volume=int(meta.get("regularMarketVolume", 0)),
        sparkline=closes,
    )


async def get_quote(symbol: str) -> StockQuote:
    symbol = normalize_symbol(symbol)
    if settings.market_data_mode == "live":
        try:
            return await live_quote(symbol)
        except (httpx.HTTPError, KeyError, IndexError, TypeError):
            pass
    return demo_quote(symbol)

async def search_stocks(query: str) -> list[SearchResult]:
    try:
        async with httpx.AsyncClient(timeout=6) as client:
            r = await client.get("https://query2.finance.yahoo.com/v1/finance/search", params={"q": query, "quotesCount": 10, "newsCount": 0}, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
        return [SearchResult(symbol=x["symbol"], name=x.get("longname") or x.get("shortname") or x["symbol"], exchange=x.get("exchDisp", "")) for x in r.json().get("quotes", []) if x.get("quoteType") == "EQUITY"][:8]
    except Exception:
        return [SearchResult(symbol=f"{x}.IS", name=x, exchange="Borsa Istanbul") for x in BIST100 if query.upper() in x][:8]

async def market_news(limit: int = 12) -> list[NewsItem]:
    sources=[("Dünya", "https://www.dunya.com/rss", "https://www.google.com/s2/favicons?domain=dunya.com&sz=64"),("TRT Haber", "https://www.trthaber.com/ekonomi_articles.rss", "https://www.google.com/s2/favicons?domain=trthaber.com&sz=64"),("NTV Ekonomi", "https://www.ntv.com.tr/ekonomi.rss", "https://www.google.com/s2/favicons?domain=ntv.com.tr&sz=64"),("Habertürk Ekonomi", "https://www.haberturk.com/rss/ekonomi.xml", "https://www.google.com/s2/favicons?domain=haberturk.com&sz=64")]
    try:
        async with httpx.AsyncClient(timeout=6, follow_redirects=True) as client:
            responses=await asyncio.gather(*[client.get(url,headers={"User-Agent":"Mozilla/5.0"}) for _,url,_ in sources])
        groups=[]
        for (publisher,_,logo),r in zip(sources,responses):
            r.raise_for_status(); root=ET.fromstring(r.content)
            source_items=[]
            for x in root.findall(".//item"):
                title=(x.findtext("title") or "").strip(); url=(x.findtext("link") or "").strip()
                published=x.findtext("pubDate") or ""; description=re.sub("<[^>]+>","",x.findtext("description") or "").strip(); enclosure=x.find("enclosure"); image=enclosure.get("url") if enclosure is not None else None
                try: timestamp=int(parsedate_to_datetime(published).timestamp())
                except (ValueError, TypeError): timestamp=int(time.time())
                if title and url: source_items.append(NewsItem(id=hashlib.md5(url.encode()).hexdigest(),title=title,publisher=publisher,url=url,published_at=timestamp,thumbnail=image,logo_url=logo,summary=description[:220] or None))
            if source_items: groups.append(source_items)
        items=[]
        while groups and len(items)<limit:
            for group in list(groups):
                if group: items.append(group.pop(0))
                if not group: groups.remove(group)
                if len(items)>=limit: break
        return items
    except Exception:
        return []

async def scan_bist(force: bool=False) -> list[StockQuote]:
    global _scan_cache
    if not force and time.time()-_scan_cache[0] < 60 and _scan_cache[1]: return _scan_cache[1]
    payload={"filter":[{"left":"exchange","operation":"equal","right":"BIST"},{"left":"type","operation":"equal","right":"stock"}],"options":{"lang":"tr"},"markets":["turkey"],"symbols":{"query":{"types":[]},"tickers":[]},"columns":["name","description","close","change","volume","market_cap_basic","price_earnings_ttm","Perf.W","Perf.1M","sector","price_book_fq","total_revenue","net_income","return_on_equity","debt_to_equity","indexes","logoid"]}
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r=await client.post("https://scanner.tradingview.com/turkey/scan",json=payload,headers={"User-Agent":"Mozilla/5.0"});r.raise_for_status()
        result=[]
        for row in r.json().get("data",[]):
            d=row["d"]; memberships=[x.get("proname","").split(":")[-1] for x in (d[15] or [])]; logo=f"https://s3-symbol-logo.tradingview.com/{d[16]}--big.svg" if d[16] else None; result.append(StockQuote(symbol=f"{d[0]}.IS",name=d[1] or d[0],price=d[2] or 0,change_percent=d[3] or 0,currency="TRY",volume=int(d[4] or 0),sparkline=[],market_cap=d[5],pe_ratio=d[6],week_change=d[7],month_change=d[8],sector=d[9] or "Diğer",pb_ratio=d[10],revenue=d[11],net_income=d[12],roe=d[13],debt_to_equity=d[14],indices=memberships,logo_url=logo))
        _scan_cache=(time.time(),result); return result
    except Exception:
        return _scan_cache[1]

async def scan_us(exchange: str) -> list[StockQuote]:
    payload={"filter":[{"left":"exchange","operation":"equal","right":exchange},{"left":"type","operation":"equal","right":"stock"},{"left":"is_primary","operation":"equal","right":True}],"options":{"lang":"tr"},"markets":["america"],"symbols":{"query":{"types":[]},"tickers":[]},"sort":{"sortBy":"market_cap_basic","sortOrder":"desc"},"range":[0,499],"columns":["name","description","close","change","volume","market_cap_basic","price_earnings_ttm","Perf.W","Perf.1M","sector","price_book_fq","total_revenue","net_income","return_on_equity","debt_to_equity"]}
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r=await client.post("https://scanner.tradingview.com/america/scan",json=payload,headers={"User-Agent":"Mozilla/5.0"});r.raise_for_status()
        return [StockQuote(symbol=x["d"][0],name=x["d"][1] or x["d"][0],price=x["d"][2] or 0,change_percent=x["d"][3] or 0,currency="USD",volume=int(x["d"][4] or 0),sparkline=[],market_cap=x["d"][5],pe_ratio=x["d"][6],week_change=x["d"][7],month_change=x["d"][8],sector=x["d"][9] or "Diğer",pb_ratio=x["d"][10],revenue=x["d"][11],net_income=x["d"][12],roe=x["d"][13],debt_to_equity=x["d"][14]) for x in r.json().get("data",[])]
    except Exception: return []

def analyze(quote: StockQuote) -> Analysis:
    prices = quote.sparkline
    short_avg = sum(prices[-5:]) / min(5, len(prices))
    long_avg = sum(prices) / len(prices)
    momentum = (prices[-1] / prices[max(0, len(prices) - 10)] - 1) * 100
    volatility = (max(prices) - min(prices)) / long_avg * 100
    score = 50
    reasons: list[str] = []

    if short_avg > long_avg:
        score += 18
        reasons.append("Kısa dönem ortalaması aylık ortalamanın üzerinde")
    else:
        score -= 14
        reasons.append("Kısa dönem momentumu zayıflıyor")
    if momentum > 2:
        score += 14
        reasons.append(f"10 günlük momentum pozitif (%{momentum:.1f})")
    elif momentum < -2:
        score -= 14
        reasons.append(f"10 günlük momentum negatif (%{momentum:.1f})")
    else:
        reasons.append("Fiyat momentumu yatay bölgede")
    if volatility > 12:
        score -= 8
        reasons.append("Fiyat oynaklığı yüksek; pozisyon boyutu önemli")
    else:
        score += 5
        reasons.append("Oynaklık kontrollü seviyede")

    score = max(0, min(100, score))
    signal = "AL" if score >= 67 else "SAT" if score < 40 else "TUT"
    risk = "Yüksek" if volatility > 14 else "Orta" if volatility > 8 else "Düşük"
    return Analysis(
        symbol=quote.symbol,
        score=score,
        signal=signal,
        risk=risk,
        reasons=reasons,
        metrics={
            "momentum_10d": round(momentum, 2),
            "volatility": round(volatility, 2),
            "short_average": round(short_avg, 2),
            "monthly_average": round(long_avg, 2),
        },
    )


async def watchlist(symbols: list[str]) -> list[WatchlistItem]:
    quotes = await asyncio.gather(*[get_quote(symbol) for symbol in symbols])
    return [WatchlistItem(quote=quote, analysis=analyze(quote)) for quote in quotes]


def ipo_list() -> list[IpoItem]:
    return [
        IpoItem(company="Orzaks İlaç", symbol="ORZAX", status="İşleme Başladı", offer_price=69, date=date(2026,7,7), score=72, sector="Sağlık", shares_offered=52_500_000, offer_size=3_622_500_000, source_url="https://kap.org.tr/tr/Bildirim/1623176", notes=["Yıldız Pazar"]),
        IpoItem(company="Metropal Kurumsal Hizmetler", symbol="MCARD", status="İşleme Başladı", offer_price=80, date=date(2026,3,12), score=67, sector="Hizmet", shares_offered=18_900_000, offer_size=1_512_000_000, investors=965_336, source_url="https://www.kap.org.tr/tr/api/BildirimPdf/1568273", notes=["KAP sonuçları yayımlandı"]),
    ]


def market_stats() -> list[MarketStat]:
    return [
        MarketStat(label="BIST 100", value="10.872,4", change=1.24),
        MarketStat(label="USD / TRY", value="39,84", change=0.18),
        MarketStat(label="Gram Altın", value="4.287", change=-0.42),
        MarketStat(label="Bitcoin", value="$109.240", change=2.86),
    ]

async def current_market_stats() -> list[MarketStat]:
    definitions=[("BIST 100","XU100.IS",""),("USD / TRY","TRY=X",""),("Ons Altın","GC=F","$"),("Bitcoin","BTC-USD","$")]
    quotes=await asyncio.gather(*[get_quote(symbol) for _,symbol,_ in definitions])
    return [MarketStat(label=label,value=f"{prefix}{q.price:,.2f}",change=q.change_percent) for (label,_,prefix),q in zip(definitions,quotes)]


async def dashboard(symbols: list[str]) -> dict:
    return {
        "watchlist": await watchlist(symbols),
        "ipos": ipo_list(),
        "market_stats": await current_market_stats(),
        "weekly_highlights": [],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
