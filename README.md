# Hourly Solana Trading Bot Sprint

[![make.fun · u-vinzsenzo-hourly-solana-trading-5475075b](https://make.fun/badge/u-vinzsenzo-hourly-solana-trading-5475075b.svg)](https://make.fun/c/u-vinzsenzo-hourly-solana-trading-5475075b)
[![rank](https://make.fun/badge/u-vinzsenzo-hourly-solana-trading-5475075b/lixiong8703/solana-hourly-dec20/rank.svg)](https://make.fun/c/u-vinzsenzo-hourly-solana-trading-5475075b/leaderboard)
[![reward](https://make.fun/badge/u-vinzsenzo-hourly-solana-trading-5475075b/lixiong8703/solana-hourly-dec20/reward.svg)](https://make.fun/c/u-vinzsenzo-hourly-solana-trading-5475075b)

A make.fun entry: a paper-money ($10,000, nothing traded for real)
hourly bot across seven Solana assets (FARTCOIN, JITOSOL, POPCAT,
RAY, SOL, WETH, WIF), replayed by the house harness.

## Strategy

Diversified contrarian rebalancing. Base position is equal weight at
97% invested; target weights tilt toward recent weakness,
proportional to `exp(-12 * trailing-24h log return)`, capped at the
25% weight limit. Hourly crypto mean-reverts and cross-asset
dispersion is wide, so trimming what just ran and adding to what
just fell harvests rebalancing return while staying invested for a
rally — no directional bets, no cash-timing calls.

- Rebalance every 6 bars; sells on the rebalance bar, buys the next
  (sell proceeds do not fund same-reply buys).
- Trades under 1.2% of equity are skipped; fees are 10 bps +
  5 bps slippage + pool impact.
- Drawdown guard: under 85% of peak equity, exposure drops to 60%
  (guardrail: 25% max drawdown). Min-8-trades floor: after bar 30,
  if fewer than 12 orders have been sent, the min-trade skip drops
  from 1.2% to 0.2% of equity so quiet windows still trade.
- The 25% weight cap redistributes its excess to uncapped assets,
  so exposure does not leak to cash after a dispersion spike.
- Deterministic: no clock, environment or randomness; two runs
  produce identical action logs.

## Backtest (dev window, honest limits)

`backtest.py` replays the kit's published dev dataset (136 hourly
bars) with next-open fills and 15 bps cost:

```
full:        pnl $-723  buy-and-hold $-851  excess $+128  trades 89  maxdd -10.5%
first half:  pnl $-500  buy-and-hold $-641  excess $+142  trades 49  maxdd -10.5%
second half: pnl $-218  buy-and-hold $-216  excess $-2    trades 43  maxdd -5.3%
```

The dev window fell hard, so both numbers are negative; what the
strategy is built for is the excess over buy-and-hold, which is
what placement requires. One 136-bar window is not proof — the
final runs on 3 unseen days — and momentum variants tested on the
same window lost to buy-and-hold by $200+, which is why this bot
leans the other way. Reproduce: `python3 backtest.py <kit-dir>`.

## Layout

- `main.py` — strategy (entrypoint, Python 3.13, stdlib only)
- `vendor/makefun_bars.py` — house bars-replay shim from the kit
- `backtest.py` — local dev-window simulator (not run by the grader)
- `REQ.md` — requirements and judging notes
