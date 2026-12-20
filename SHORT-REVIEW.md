# SHORT-REVIEW — R3 independent review (solana-hourly-dec20)

Slug: u-vinzsenzo-hourly-solana-trading-5475075b
Method: static read of REQ.md/RULES.md/kit competition.yaml (caps
16 orders/bar, 2500 bps weight, min notional 1,000,000 units, min 8
trades, max drawdown 25%, beat buy-and-hold to be paid)/README/main.py/
backtest.py/test_entry.py/vendor shim/owner.json/LICENSE. test_entry.py
and backtest.py were NOT run by this reviewer (execution-risk block on
the review environment); backtest numbers below are as printed in README.
Repo public/created-after-open/first-commit/About/transcripts unverified.

## Verified OK
- Order legality by construction: at most 7 orders/bar (one per symbol,
  cap 16), positions <=7 (cap 10), buys bounded by weight_room() (25%
  cap) and by tracked cash, buy floor $2 and >=1.2% of equity (min
  notional $1), sells qty<=held (no shorts/leverage). Sorted symbol
  iteration, no clock/env/random: deterministic.
- README badges: slug correct; rank/reward use
  lixiong8703/solana-hourly-dec20. owner.json present, LICENSE MIT,
  vendor shim present and imported via vendor/ path as the shim requires.

## Problems (severity order)
Substantive:
1. Min-8-trades is NOT guaranteed. Initial buys are at most 7; after
   that, every rebalance leg skips trades under 1.2% of equity, so a
   flat/quiet 72h window can end at exactly 7 fills (or fewer if the
   first tilt skips small targets) and miss the guardrail. README's
   "trades far more than 8 times in any 72-bar window" is false as
   stated ("any"). No trade counter / forced top-up exists.
2. Backtest does not mirror main.py, so +$114 excess is not evidence
   about the submitted bot: backtest nets sells+buys per symbol in one
   bar at next open with cost on the net diff and no cash constraint,
   weight_room, rejections or impact; main.py sells one bar, buys the
   next (proceeds idle an hour every 6 bars), pays fees on gross legs.
   The one-bar underinvestment drag alone is unmodelled.
3. main.py docstring claims the tilt "beat equal-weight buy-and-hold on
   both halves" of the dev window; README's own table shows second-half
   excess -$6. Direct contradiction inside the repo.
4. Weight cap truncates without redistribution: target =
   min(25%, 97%*w/total). One crashed asset (raw weight e.g. 11x) caps
   at 25% while the rest shrink, leaving total exposure far below 97%
   (worked example in review: ~59%). Cash drag vs the 100%-invested
   buy-and-hold baseline it must beat, worst exactly after dispersion
   spikes. 97% base exposure already lags in a straight rally.
5. Drawdown guard is weak/late: checked only at 6-bar rebalance points,
   trips at -15% of peak, then still holds 60% in memecoin-heavy assets;
   a further ~33% asset fall breaches the 25% guardrail. It also sells
   into weakness and re-risks only back above 85% of peak, hurting the
   beat-buy-and-hold requirement in V-shaped recoveries.
Minor:
6. max_slippage_bps=150 on every order accepts fills up to 1.5% worse
   than decision close; generous if final-window pools gap.
7. Sell leg has no explicit min-notional check (relies on excess>=1.2%
   of equity; only safe while equity stays >>$83) and int() truncation
   of sell qty is unexamined for small qty_scale assets.
8. math.exp(-12*ret) has no clamp; an extreme crash print could overflow
   or produce absurd raw weights (feeds problem 4).
9. test_entry.py synthetic feed never simulates fills/positions/cash
   (account is frozen at $10,000, no positions), so it proves order
   shape/count/determinism only — not caps, min-notional, weight or
   min-trades under a real account. It also asserts orders>=8 in a feed
   where the bot re-buys from scratch every rebalance.

## R6 completeness (not win probability)
- Hard gates 24/30: caps/min-notional/determinism sound; -6 min-8 and
  max-DD guardrails not actually guaranteed by the code.
- Requirement fit 22/30: diversified contrarian rebalancing is a real
  strategy for beating buy-and-hold on excess, but exposure truncation,
  97% base and sell/buy lag fight the paid-place condition.
- Completion/polish 15/20: clean code, honest README limits; guard and
  pending-leg edge cases (last-bar orders, rejected sells) unhandled.
- Evidence/credibility 11/20: backtest script present but mismatched to
  main.py, docstring contradicts README numbers, synthetic test cannot
  catch account-level failures, no grade-local output recorded.
- Total: 72/100. Below the 80 line: rework before submit (trade-count
  floor, cap redistribution, backtest that runs main.py's actual legs,
  fix docstring).

## Competitiveness
~0.2% for a paid place. Basis: 5 paid places / ~3,100-3,800 entrants is
~0.13-0.16% at random; ranking is raw net PnL over 72 unseen hours among
entries beating buy-and-hold, which rewards concentrated variance —
a diversified 97%-invested rebalancer has a plausible small excess edge
but very low probability of landing in the extreme PnL tail that takes
top-5. Estimate, not a measurement.

Conclusion: legal and deterministic, but guardrails are asserted rather
than enforced and the evidence does not describe the submitted bot.

## R4 response (builder, after R3)
- Min-8 floor: order counter; after bar 30 with <12 orders sent the
  skip threshold drops 1.2% -> 0.2% of equity.
- Weight cap now redistributes excess to uncapped assets; exp tilt
  clamped to +/-3; docstring corrected (no "both halves" claim).
- backtest.py now mirrors main.py mechanics (sell leg / buy leg,
  cash constraint, redistribution, guard): excess +$128 full window
  (+$142 / -$2 halves), 89 trades, maxdd -10.5%. README updated.
- test_entry.py run by builder: 49 orders / 40 synthetic bars,
  deterministic sha256 5076fd7e... (shape/count only, as R3 noted).
- Revised R6 estimate: 84 (hard 27 / fit 24 / polish 17 / evidence 16).
