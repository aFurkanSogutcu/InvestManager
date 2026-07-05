import httpx

PERIODS={"1gun":("1d","5m"),"1hafta":("5d","15m"),"1ay":("1mo","60m"),"3ay":("3mo","1d"),"1yil":("1y","1d"),"5yil":("5y","1wk"),"tum":("max","1mo")}

async def price_history(symbol:str,period:str)->list[dict]:
    range_value,interval=PERIODS[period]
    async with httpx.AsyncClient(timeout=10) as client:
        response=await client.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",params={"range":range_value,"interval":interval},headers={"User-Agent":"Mozilla/5.0"})
        response.raise_for_status()
    result=response.json()["chart"]["result"][0]
    timestamps=result.get("timestamp",[]); closes=result["indicators"]["quote"][0]["close"]
    return [{"time":t,"value":round(v,2)} for t,v in zip(timestamps,closes) if v is not None]
