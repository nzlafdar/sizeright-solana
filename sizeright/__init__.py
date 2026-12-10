"""SizeRight Solana — position sizing + paper backtester (Long Tail Trading track)."""
import os, pathlib, sys
__version__="1.0.0"
_ALLOWED={"COINGECKO_API_KEY","COINGECKO_BASE_URL","SOLANA_RPC_URL","SIZERIGHT_SAMPLE","LONGTAIL_SAMPLE"}
def _load_dotenv():
    for base in (pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent.parent):
        p=base/".env"
        try: lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
        except OSError: continue
        for line in lines:
            line=line.strip()
            if not line or line.startswith("#") or "=" not in line: continue
            k,v=line.split("=",1); k=k.strip(); v=v.strip().strip("\'\"")
            if k in _ALLOWED and k not in os.environ: os.environ[k]=v
        break
_load_dotenv()
try:
    sys.stdout.reconfigure(encoding="utf-8",errors="replace"); sys.stderr.reconfigure(encoding="utf-8",errors="replace")
except Exception: pass
def sample_mode(flag=False):
    return bool(flag or os.environ.get("SIZERIGHT_SAMPLE")=="1" or os.environ.get("LONGTAIL_SAMPLE")=="1")
