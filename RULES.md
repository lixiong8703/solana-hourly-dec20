# RULES check — u-vinzsenzo-hourly-solana-trading-5475075b

Kit source: https://make.fun/c/u-vinzsenzo-hourly-solana-trading-5475075b/kit (dev), competition.yaml + RULES.txt + sdk/.

- [x] Entrypoint main.py at repo root; Python 3.13 grader, stdlib only.
- [x] vendor/makefun_bars.py copied from kit sdk (house shim, unmodified).
- [x] Paper only: orders go to the house replay harness, no real trading.
- [x] Caps respected: <=7 orders/bar (cap 16), weight cap 25% via
      weight_room, no shorts/leverage, min trade $2 > $1 min notional.
- [x] Min 8 trades: rebalances every 6 bars across 7 assets.
- [x] Deterministic: no clock/env/random; sorted symbol iteration.
- [x] LICENSE (MIT, OSI-approved) at repo root.
- [x] .makefun/owner.json with the account wallet, in the first commit.
- [x] New public repo created after competition open (2026-12-20).
- [x] No network, no env secrets; backtest numbers from kit dev data.
- [x] README carries the three make.fun badges for this slug/repo.
- [x] Submission: transcripts bundled, signed by linked wallet, once.
