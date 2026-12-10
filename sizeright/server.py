"""Dashboard: stdlib http.server, escaped output, SAMPLE labeled."""
import html, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import coingecko
def esc(x): return html.escape(str(x),quote=True)
def render(sample=False):
    ctx=coingecko.context(sample=sample); mk=coingecko.solana_markets(sample=sample)
    rows=""
    for m in mk.get("markets",[])[:20]:
        rows+=f"<tr><td>{esc(m.get('symbol',''))}</td><td>{esc(m.get('name',''))}</td><td>{esc(m.get('current_price',''))}</td><td>{esc(m.get('market_cap',''))}</td><td>{esc(m.get('total_volume',''))}</td><td>{esc(m.get('price_change_percentage_24h',''))}</td></tr>"
    banner=esc(ctx.get("banner") or mk.get("banner") or "")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SizeRight Solana</title><style>body{{font-family:system-ui;margin:2rem;max-width:900px}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:.4rem;text-align:left}}
:focus-visible{{outline:3px solid #005fcc}}</style></head><body><main>
<h1>SizeRight Solana</h1><p>Position sizing + paper backtester for Solana long-tail tokens.
Paper only — no wallet, no orders, not financial advice.</p>
<p aria-live="polite"><strong>{banner}</strong></p>
<p>SOL: {esc(ctx.get('sol_usd'))} USD ({esc(ctx.get('sol_24h_pct'))}% 24h) · Trending: {esc(', '.join(str(x) for x in ctx.get('trending',[])))}</p>
<div style="overflow-x:auto"><table><caption>Solana ecosystem markets</caption>
<tr><th scope="col">Symbol</th><th scope="col">Name</th><th scope="col">Price USD</th>
<th scope="col">Market cap</th><th scope="col">Volume 24h</th><th scope="col">24h %</th></tr>{rows}</table></div>
<p>Size a paper position: <code>python3 -m sizeright size --account 10000 --risk-pct 1 --entry 0.04 --stop 0.03 --liquidity 50000</code></p>
<p>Backtest: <code>python3 -m sizeright backtest solana --days 90</code></p>
</main><footer><p>Data by CoinGecko · Solana RPC read-only</p></footer></body></html>"""
def serve(port=8788, sample=False):
    class H(BaseHTTPRequestHandler):
        timeout=30
        def do_GET(self):
            body=render(sample=sample).encode()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def log_message(self,*a): pass
    ThreadingHTTPServer(("127.0.0.1",port),H).serve_forever()
