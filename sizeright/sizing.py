"""Pure position-sizing math. No network, no orders, paper only."""
import math
def _pos(x,name):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(x)
def cpmm_slippage_pct(notional, liquidity):
    """Approx price impact (%) for a constant-product pool.
    Pool holds liquidity/2 quote; buying `notional` moves price by
    notional/(liquidity/2) in the simple CPMM model, capped at 100%."""
    n=_pos(notional,"notional"); l=_pos(liquidity,"liquidity")
    return min(100.0, 100.0*n/(l/2.0+n))
def size_position(account_usd, risk_pct, entry, stop, liquidity_usd=None,
                  max_account_pct=10.0, max_liquidity_pct=1.0):
    account=_pos(account_usd,"account_usd"); entry=_pos(entry,"entry"); stop=_pos(stop,"stop")
    risk=_pos(risk_pct,"risk_pct")
    if risk>100: raise ValueError("risk_pct must be <= 100")
    if stop>=entry: raise ValueError("stop must be below entry for a long position")
    for v,n in ((max_account_pct,"max_account_pct"),(max_liquidity_pct,"max_liquidity_pct")):
        _pos(v,n)
        if v>100: raise ValueError(f"{n} must be <= 100")
    risk_usd=account*risk/100.0
    stop_distance_pct=(entry-stop)/entry*100.0
    uncapped=risk_usd/((entry-stop)/entry)
    caps={"risk":uncapped,"account":account*max_account_pct/100.0}
    if liquidity_usd is not None:
        caps["liquidity"]=_pos(liquidity_usd,"liquidity_usd")*max_liquidity_pct/100.0
    binding=min(caps,key=caps.get); notional=caps[binding]
    qty=notional/entry
    warnings=[]
    if binding!="risk": warnings.append(f"size capped by {binding} limit, not by risk budget")
    slip=cpmm_slippage_pct(notional,liquidity_usd) if liquidity_usd else None
    if slip is not None and slip>2: warnings.append(f"estimated CPMM price impact {slip:.2f}% exceeds 2%")
    if stop_distance_pct<5: warnings.append("stop is <5% away: normal long-tail volatility will likely hit it")
    ladder=[]
    for mult,frac in ((2.0,0.5),(5.0,0.25),(10.0,0.25)):
        ladder.append({"multiple":mult,"price":entry*mult,"sell_fraction_of_original":frac,
                       "proceeds_usd":notional*mult*frac})
    return {"account_usd":account,"risk_pct":risk,"risk_usd":risk_usd,"entry":entry,"stop":stop,
            "stop_distance_pct":stop_distance_pct,"uncapped_notional_usd":uncapped,
            "notional_usd":notional,"quantity":qty,"binding_cap":binding,
            "max_loss_usd":notional*(entry-stop)/entry,
            "est_slippage_pct":slip,"take_profit_ladder":ladder,"warnings":warnings,
            "note":"Paper sizing only. Not financial advice, not a buy signal."}
