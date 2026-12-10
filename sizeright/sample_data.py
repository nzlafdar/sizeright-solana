"""Deterministic SAMPLE data. Labeled, offline, never live numbers."""
import math
def sample_prices(n=120):
    # deterministic pseudo-market: trend + cycles, no randomness
    return [round(100*(1+0.0015*i)*(1+0.08*math.sin(i/9.0)+0.04*math.sin(i/3.7)),4) for i in range(n)]
SAMPLE_MARKETS=[
 {"id":"solana","symbol":"sol","name":"Solana","current_price":61.30,"market_cap":34000000000,
  "total_volume":2100000000,"price_change_percentage_24h":2.4},
 {"id":"sample-longtail","symbol":"slt","name":"Sample Longtail (SAMPLE)","current_price":0.042,
  "market_cap":4200000,"total_volume":840000,"price_change_percentage_24h":-6.1},
]
SAMPLE_CONTEXT={"source":"sample","sol_usd":61.30,"sol_24h_pct":2.4,
 "trending":["SOL","BTC","SAMPLE"],"banner":"SAMPLE DATA - deterministic sample mode, no network calls. Not live numbers."}
