"""CLI: context | markets | size | backtest | check-mint | serve"""
import argparse, json, sys
from . import coingecko, solana
from .backtest import backtest
from .server import serve
from .sizing import size_position
def main(argv=None):
    p=argparse.ArgumentParser(prog="sizeright",description="SizeRight Solana — paper position sizing + backtester. Data by CoinGecko.")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("context","markets"):
        s=sub.add_parser(name); s.add_argument("--sample",action="store_true")
    s=sub.add_parser("size"); s.add_argument("--account",type=float,required=True)
    s.add_argument("--risk-pct",type=float,required=True); s.add_argument("--entry",type=float,required=True)
    s.add_argument("--stop",type=float,required=True); s.add_argument("--liquidity",type=float)
    s.add_argument("--max-account-pct",type=float,default=10.0); s.add_argument("--max-liquidity-pct",type=float,default=1.0)
    s=sub.add_parser("backtest"); s.add_argument("coin_id"); s.add_argument("--days",type=int,default=180)
    s.add_argument("--fast",type=int,default=5); s.add_argument("--slow",type=int,default=20)
    s.add_argument("--fee-bps",type=float,default=25.0); s.add_argument("--slippage-bps",type=float,default=50.0)
    s.add_argument("--sample",action="store_true")
    s=sub.add_parser("check-mint"); s.add_argument("mint")
    s=sub.add_parser("serve"); s.add_argument("port",type=int,nargs="?",default=8788); s.add_argument("--sample",action="store_true")
    a=p.parse_args(argv)
    try:
        if a.cmd=="context": out=coingecko.context(sample=a.sample)
        elif a.cmd=="markets": out=coingecko.solana_markets(sample=a.sample)
        elif a.cmd=="size": out=size_position(a.account,a.risk_pct,a.entry,a.stop,a.liquidity,a.max_account_pct,a.max_liquidity_pct)
        elif a.cmd=="backtest":
            series=coingecko.market_chart_prices(a.coin_id,days=a.days,sample=a.sample)
            out={"coin_id":a.coin_id,"source":series["source"],"banner":series.get("banner"),
                 "attribution":"Data by CoinGecko",**backtest(series["prices"],a.fast,a.slow,a.fee_bps,a.slippage_bps)}
        elif a.cmd=="check-mint": out=solana.mint_risk(a.mint)
        elif a.cmd=="serve":
            print(f"SizeRight dashboard http://127.0.0.1:{a.port}"); serve(a.port,sample=a.sample); return 0
    except Exception as e:  # clean CLI error, no traceback for network/RPC failures
        print(f"error: {e}",file=sys.stderr); return 1
    print(json.dumps(out,indent=2,allow_nan=False)); return 0
if __name__=="__main__": raise SystemExit(main())
