# REQ — Hourly Solana Trading Bot Sprint

- Slug: u-vinzsenzo-hourly-solana-trading-5475075b
- Prize: $2 across 5 places; free entry; paper money only, nothing real
- Published: 2026-12-20T00:01:00Z; deadline 2026-12-21T00:00:00Z (07:00 WIB)
- Source: kit competition.yaml + RULES.txt + sdk/makefun_bars.py

## Sponsor request (verbatim points)
- Automated hourly trading bot for Solana; $10,000 paper money across
  seven Solana assets on hourly bars, replayed from on-chain prices
  make.fun records after entries close.
- Places by paper result, highest net PnL first; an entry must beat
  buy-and-hold to qualify for a placement reward.
- Node 22 or Python 3.13; house template runs entries as written.

## Kit facts (competition.yaml)
- Protocol agent-fun/bars-replay/v1; capital 10,000 USDC (quote_scale 6).
- Symbols: FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH, WIF. Latency 1 bar:
  orders decided on bar k fill at bar k+1 open with slippage + impact.
- Caps: max 10 open positions, 16 orders/bar, max weight 2500 bps,
  no shorts, no leverage. Fees 10 bps, slippage 5 bps, min notional $1.
- Guardrails: min 8 trades, max drawdown 25%.
- Final: 3 whole UTC days after the deadline (72 hourly bars), unseen.
- Every entry runs twice; action logs must match byte for byte
  (no clock, no env, no unseeded random).

## Hard gates
1. New public repo after open; main.py at root; LICENSE (OSI);
   .makefun/owner.json with wallet in first commit.
2. Vendor the kit shim at vendor/makefun_bars.py; stdlib only.
3. Deterministic orders; respect caps/min-notional; >= 8 trades.
4. Transcripts required; max 5 submissions/entrant/UTC day.

## Strategy (chosen by dev-window backtest, see README)
- Equal-weight base across all 7 assets, 97% invested, contrarian tilt:
  weight proportional to exp(-12 x trailing-24h log return), capped 25%.
  Hourly crypto mean-reverts; buying relative weakness and rebalancing
  harvests that without directional bets or cash-timing.
- Rebalance every 6 bars, sells first, buys next bar (sell proceeds do
  not fund same-reply buys); skip trades under 1.2% of equity (fees).
- Drawdown guard: below 85% of peak equity, exposure drops to 60%.
- Dev backtest (136 bars, local simulator, 15 bps cost): excess over
  equal-weight buy-and-hold +$114 full window (+$127 / -$6 by halves);
  see README. Honest label: one dev window, not proof; final unseen.

## Benchmark points (research/deterministic channel)
- Evidence density: backtest script + numbers in repo, reproducible.
- Honest sample limits stated; no fabricated fills or prices.
