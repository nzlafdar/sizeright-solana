"""Solana public RPC, read-only. No wallet, no signing, no orders."""
import json, os, re, urllib.request
MINT_RE=re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
DEFAULT_RPCS=["https://api.mainnet-beta.solana.com","https://solana-rpc.publicnode.com"]
def valid_mint(m): return isinstance(m,str) and bool(MINT_RE.match(m))
def _rpc_urls():
    urls=[]; env=os.environ.get("SOLANA_RPC_URL","").strip()
    if env.startswith("https://"): urls.append(env)
    for u in DEFAULT_RPCS:
        if u not in urls: urls.append(u)
    return urls
def _rpc(method,params):
    body=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()
    last=None
    for url in _rpc_urls():
        try:
            req=urllib.request.Request(url,data=body,headers={"Content-Type":"application/json","User-Agent":"SizeRightSolana/1.0"})
            with urllib.request.urlopen(req,timeout=15) as r: raw=r.read(2_000_001)
            if len(raw)>2_000_000: raise ValueError("response too large")
            d=json.loads(raw.decode("utf-8","replace"))
            if "error" in d: raise ValueError(f"RPC error: {d['error']}")
            return d.get("result")
        except Exception as e: last=e; continue
    raise last
def mint_risk(mint):
    if not valid_mint(mint): raise ValueError("invalid Solana mint address")
    info=_rpc("getAccountInfo",[mint,{"encoding":"jsonParsed"}])
    value=(info or {}).get("value")
    if not value: return {"mint":mint,"found":False,"note":"mint account not found on Solana mainnet"}
    parsed=value.get("data",{}).get("parsed",{}).get("info",{})
    supply=_rpc("getTokenSupply",[mint]); sup=(supply or {}).get("value",{})
    try:
        largest=_rpc("getTokenLargestAccounts",[mint]); accts=(largest or {}).get("value",[])[:20]
    except Exception:
        accts=[]  # holder concentration unverified, reported as None below
    total=float(sup.get("uiAmount") or 0)
    pcts=sorted((float(a.get("uiAmount") or 0)/total*100.0 for a in accts),reverse=True) if total>0 else []
    return {"mint":mint,"found":True,"decimals":parsed.get("decimals"),
            "mint_authority":parsed.get("mintAuthority"),"freeze_authority":parsed.get("freezeAuthority"),
            "supply_ui":total,"top10_holder_pct":round(sum(pcts[:10]),2) if pcts else None,
            "largest_holder_pct":round(pcts[0],2) if pcts else None,
            "note":"Read-only Solana RPC. Authorities still set = issuer can mint/freeze; treat as risk."}
