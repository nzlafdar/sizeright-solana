"""CoinGecko client: capped reads, clamped Retry-After, honest SAMPLE fallback."""
import json, math, os, time, urllib.error, urllib.parse, urllib.request
from . import sample_mode
from .sample_data import SAMPLE_CONTEXT, SAMPLE_MARKETS, sample_prices
MAX_BYTES=2_000_000
def retry_after_wait(value, default=5.0):
    try: w=float(value)
    except (TypeError,ValueError): return default
    if not math.isfinite(w): return default
    return max(0.0,min(w,20.0))
def _base():
    b=os.environ.get("COINGECKO_BASE_URL","https://api.coingecko.com/api/v3").rstrip("/")
    host=urllib.parse.urlparse(b).hostname or ""
    if not (host=="coingecko.com" or host.endswith(".coingecko.com")):
        raise ValueError("COINGECKO_BASE_URL host must be coingecko.com")
    return b
def _get(path, params=None):
    url=_base()+path
    if params: url+="?"+urllib.parse.urlencode(params)
    headers={"User-Agent":"SizeRightSolana/1.0","Accept":"application/json"}
    key=os.environ.get("COINGECKO_API_KEY")
    if key: headers["x-cg-pro-api-key" if "pro-api" in _base() else "x-cg-demo-api-key"]=key
    last=None
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers=headers)
            with urllib.request.urlopen(req,timeout=15) as r:
                raw=r.read(MAX_BYTES+1)
            if len(raw)>MAX_BYTES: raise ValueError("response too large")
            return json.loads(raw.decode("utf-8","replace"))
        except urllib.error.HTTPError as e:
            last=e
            if e.code==429 and attempt<2:
                time.sleep(retry_after_wait(e.headers.get("Retry-After"))); continue
            if e.code>=500 and attempt<2:
                time.sleep(1.0*(attempt+1)); continue
            raise
        except (urllib.error.URLError,TimeoutError) as e:
            last=e
            if attempt<2: time.sleep(1.0*(attempt+1)); continue
            raise
    raise last
def context(sample=False):
    if sample_mode(sample): return dict(SAMPLE_CONTEXT)
    try:
        price=_get("/simple/price",{"ids":"solana","vs_currencies":"usd","include_24hr_change":"true"})
        trend=_get("/search/trending")
        sol=price.get("solana",{})
        return {"source":"coingecko","sol_usd":sol.get("usd"),"sol_24h_pct":sol.get("usd_24h_change"),
                "trending":[c.get("item",{}).get("symbol") for c in trend.get("coins",[])[:7]],
                "attribution":"Data by CoinGecko"}
    except Exception as e:
        d=dict(SAMPLE_CONTEXT); d["banner"]=f"SAMPLE DATA - CoinGecko unreachable ({type(e).__name__}). Not live numbers."
        return d
def solana_markets(sample=False, per_page=20):
    if sample_mode(sample): return {"source":"sample","markets":SAMPLE_MARKETS,"banner":SAMPLE_CONTEXT["banner"]}
    per_page=max(1,min(int(per_page),50))
    try:
        data=_get("/coins/markets",{"vs_currency":"usd","category":"solana-ecosystem",
            "order":"market_cap_desc","per_page":per_page,"page":1,"price_change_percentage":"24h"})
        return {"source":"coingecko","markets":data,"attribution":"Data by CoinGecko"}
    except Exception as e:
        return {"source":"sample","markets":SAMPLE_MARKETS,
                "banner":f"SAMPLE DATA - CoinGecko unreachable ({type(e).__name__}). Not live numbers."}
def market_chart_prices(coin_id, days=90, sample=False):
    if sample_mode(sample): return {"source":"sample","prices":sample_prices(),"banner":SAMPLE_CONTEXT["banner"]}
    cid=urllib.parse.quote(str(coin_id),safe="")
    data=_get(f"/coins/{cid}/market_chart",{"vs_currency":"usd","days":int(days)})
    prices=[p[1] for p in data.get("prices",[]) if isinstance(p,(list,tuple)) and len(p)>=2]
    return {"source":"coingecko","prices":prices,"attribution":"Data by CoinGecko"}
