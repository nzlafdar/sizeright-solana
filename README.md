# 📐 SizeRight Solana

Position sizing and a paper backtester for Solana long-tail tokens, built for
the Superteam Earn hackathon **"Long Tail: Trading & Financial Markets with
Coingecko Data"** (CoinGecko). One project, one track. This is a different
project from our AI-Agents and Analytics entries: those scan and report;
SizeRight answers *"how much can I afford to lose on this trade, and would
this rule have survived history after fees?"*

> Paper only. No wallet, no signing, no orders. Not financial advice and
> never a buy signal. Most long-tail tokens die; sizing is how you survive
> being wrong.

## Why this exists

In our own tracked trading, the fatal error was not picking a bad token —
it was position size: a $10,000 buy into a ~$21,000 pool. Contract checks
were clean; the size alone guaranteed the loss. SizeRight encodes the
opposite discipline: risk budget first, hard caps by account and by pool
liquidity, slippage estimated before entry, a take-profit ladder, and a
backtester that charges fees and slippage on every fill and never looks
ahead.

## Quick start (Python 3.10+ stdlib only, no installs)

```bash
cp .env.example .env          # optional CoinGecko API key; .env auto-loaded (allowlisted keys only)
python3 -m sizeright context                       # SOL + trending (CoinGecko)
python3 -m sizeright markets                       # Solana-ecosystem markets (CoinGecko)
python3 -m sizeright size --account 10000 --risk-pct 1 --entry 0.04 --stop 0.03 --liquidity 50000
python3 -m sizeright backtest solana --days 180    # SMA 5/20, 25bps fee + 50bps slippage
python3 -m sizeright check-mint <MINT>             # Solana RPC: authorities + top-10 holders
python3 -m sizeright serve 8788                    # dashboard → http://127.0.0.1:8788
python3 -m unittest discover -s tests -v           # 16 offline tests
```

Example `size` output (verified): account $10,000, risk 1%, entry 0.04,
stop 0.03, liquidity $50,000 → notional **$400**, max loss **$100**,
binding cap `risk`, estimated CPMM price impact **1.57%**, TP ladder
2x sell 50% / 5x sell 25% / 10x sell 25%.

Example `backtest solana --days 30` (live CoinGecko, 10 Dec 2026):
721 bars, strategy **-21.9%** vs buy-and-hold **-29.6%**, max drawdown
25.7%. We publish losing backtests: the tool's job is honest numbers,
not profit theatre. Assumptions are printed with every result (signal at
bar close, fill next bar, fees+slippage both sides, survivorship bias).

## How CoinGecko API is used

CoinGecko data is core, not decoration:

- `/simple/price` — SOL price + 24h change for context.
- `/search/trending` — trending symbols.
- `/coins/markets?category=solana-ecosystem` — market cap, volume, 24h
  change table in CLI and dashboard.
- `/coins/{id}/market_chart` — the price series the backtester runs on.

Attribution: **Data by CoinGecko** appears in CLI output and dashboard
footer. A key is read from `COINGECKO_API_KEY` in the environment (never
committed); Analyst/pro base URLs are supported and the base host is
validated to `*.coingecko.com` so a planted `.env` cannot redirect the
key. `.env` loading is allowlist-only. Without a key, public endpoints
are used; if CoinGecko is unreachable the app falls back to **clearly
labeled SAMPLE data** and never fabricates live numbers. `--sample`
(or `SIZERIGHT_SAMPLE=1`) forces deterministic offline sample mode.

## How Solana is used

Read-only Solana mainnet RPC (`getAccountInfo`, `getTokenSupply`,
`getTokenLargestAccounts`): mint/freeze authority status and top-10
holder concentration for any mint, sorted locally before summing (RPC
order is not trusted). `SOLANA_RPC_URL` can point at your own endpoint.
No wallet connection, no signing, no transactions.

## Risk model (the numbers must be right)

- Notional = risk budget ÷ stop distance, then capped by
  `max_account_pct` (default 10%) and `max_liquidity_pct` (default 1%
  of pool liquidity). The binding cap is named in the output.
- Slippage estimate uses a constant-product approximation and warns
  above 2% impact.
- Invalid inputs (NaN, infinity, stop ≥ entry, risk > 100%) are
  rejected, never silently sized.
- Backtester: no lookahead, fees+slippage both sides, drawdown,
  win rate, buy-and-hold comparison, assumptions attached.

## Layout

```
sizeright/  sizing.py backtest.py coingecko.py solana.py server.py sample_data.py __main__.py
tests/      test_sizeright.py (16 tests, offline)
demo/       demo script + video
```

MIT licensed.

Rate limits: without a key, CoinGecko public endpoints rate-limit
aggressively (HTTP 429); the client clamps `Retry-After` to 0–20s,
retries transient failures, and otherwise falls back to labeled SAMPLE
data. A free Analyst key from the hackathon removes most limits.

License: MIT, see `LICENSE`.
