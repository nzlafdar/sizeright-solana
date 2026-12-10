"""Paper backtester: no lookahead, fees+slippage on every fill."""
import math
def _clean(prices):
    out=[]
    for p in prices:
        if isinstance(p,bool) or not isinstance(p,(int,float)) or not math.isfinite(p) or p<=0:
            raise ValueError("prices must be finite positive numbers")
        out.append(float(p))
    if len(out)<10: raise ValueError("need at least 10 price points")
    return out
def sma(values,window):
    if window<1: raise ValueError("window must be >= 1")
    out=[None]*len(values); s=0.0
    for i,v in enumerate(values):
        s+=v
        if i>=window: s-=values[i-window]
        if i>=window-1: out[i]=s/window
    return out
def backtest(prices, fast=5, slow=20, fee_bps=25.0, slippage_bps=50.0, start_cash=10000.0):
    px=_clean(prices)
    if not (1<=fast<slow): raise ValueError("need 1 <= fast < slow")
    for v,n in ((fee_bps,"fee_bps"),(slippage_bps,"slippage_bps"),(start_cash,"start_cash")):
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (n=="start_cash" and v<=0):
            raise ValueError(f"{n} invalid")
    f,s=sma(px,fast),sma(px,slow)
    cost=(fee_bps+slippage_bps)/10000.0
    cash=float(start_cash); qty=0.0; trades=[]; equity=[]
    # signal known at close of bar i; fill at bar i+1 price (no lookahead)
    pending=None
    for i,p in enumerate(px):
        if pending=="buy" and qty==0:
            qty=cash*(1-cost)/p; trades.append({"bar":i,"side":"buy","price":p,"qty":qty}); cash=0.0
        elif pending=="sell" and qty>0:
            cash=qty*p*(1-cost); trades.append({"bar":i,"side":"sell","price":p,"qty":qty}); qty=0.0
        pending=None
        if f[i] is not None and s[i] is not None and i+1<len(px):
            if f[i]>s[i] and qty==0: pending="buy"
            elif f[i]<=s[i] and qty>0: pending="sell"
        equity.append(cash+qty*p)
    final=equity[-1]; peak=equity[0]; max_dd=0.0
    for e in equity:
        peak=max(peak,e); max_dd=max(max_dd,(peak-e)/peak*100.0 if peak else 0.0)
    rets=[(equity[i]/equity[i-1]-1) for i in range(1,len(equity)) if equity[i-1]>0]
    sharpe=None
    if len(rets)>1:
        m=sum(rets)/len(rets); var=sum((r-m)**2 for r in rets)/(len(rets)-1)
        if var>0: sharpe=m/math.sqrt(var)*math.sqrt(365)
    sells=[t for t in trades if t["side"]=="sell"]; buys=[t for t in trades if t["side"]=="buy"]
    wins=0
    for b,sl in zip(buys,sells):
        if sl["price"]*(1-cost)>b["price"]/(1-cost): wins+=1
    return {"bars":len(px),"fast":fast,"slow":slow,"fee_bps":fee_bps,"slippage_bps":slippage_bps,
            "start_cash":float(start_cash),"final_equity":final,
            "return_pct":(final/start_cash-1)*100.0,
            "buy_hold_return_pct":(px[-1]/px[0]-1)*100.0,
            "max_drawdown_pct":max_dd,"trades":trades,"round_trips":len(sells),
            "win_rate_pct":(wins/len(sells)*100.0 if sells else None),
            "sharpe_sqrt365_per_bar":sharpe,"open_position":qty>0,
            "assumptions":"Signal at bar close, fill next bar; fee+slippage charged both sides; "
                          "bar granularity follows CoinGecko market_chart for the requested range; "
                          "past performance does not predict future returns; survivorship bias applies "
                          "to any single surviving token series."}
