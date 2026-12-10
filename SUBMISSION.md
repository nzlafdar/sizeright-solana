# Submission draft — Long Tail: Trading & Financial Markets

Listing: https://superteam.fun/earn/listing/long-tail-trading-and-financial-markets-with-coingecko-data/
Deadline: 15 Dec 2026 23:59 UTC. Prizes: 1st $3,000 / 2nd $2,000 / 3rd $1,250 USDC + API plans.
Rule check: "One project, one track. A team may enter several tracks with
different projects and win once per track." SizeRight is a different
project from LongTail Radar (AI Agents, #352) and Narrative Rotation
(Analytics, #311).

## Project name
SizeRight Solana — position sizing & paper backtester

## Pitch (form)
SizeRight Solana sizes paper positions for Solana long-tail tokens from a
risk budget, hard-capped by account and pool liquidity with CPMM slippage
estimated before entry, and backtests SMA rules on CoinGecko market_chart
history with fees+slippage on every fill and no lookahead. Read-only
Solana RPC adds mint/freeze authority and top-10 holder checks. Paper
only: no wallet, no orders, honest losing backtests published.

## How CoinGecko API is used (form)
Core data: /simple/price (SOL context), /search/trending,
/coins/markets?category=solana-ecosystem (dashboard/CLI market table),
/coins/{id}/market_chart (backtester price series). Attribution "Data by
CoinGecko" in CLI and dashboard. Key from environment only, base host
validated, labeled SAMPLE fallback, deterministic --sample offline mode.

## How Solana is used (form)
Read-only mainnet RPC: getAccountInfo (mint/freeze authority),
getTokenSupply, getTokenLargestAccounts (top-10 concentration, sorted
locally). No wallet/signing/transactions.

## Team X
@rdfaa22

## Checklist before submit (browser, parent agent)
- [ ] Create public GitHub repo (suggested: nzlafdar/sizeright-solana), push this folder, verify README renders, no .env/key in repo.
- [ ] Record demo video <=3 min from demo/DEMO.md, post to X @rdfaa22, copy link.
- [ ] Submit on listing above via Superteam login (Gmail, laptop Chrome), paste pitch/CoinGecko/Solana fields, repo + demo links.
- [ ] Verify "Submission Received" + count, screenshot/note submission number, close tabs.
