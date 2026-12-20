"""Hourly Solana Trading Bot Sprint — make.fun entry (paper money only).

Strategy: diversified contrarian rebalancing across the seven assets.
Base position is equal weight at 97% invested; each asset's target
weight tilts toward recent weakness, proportional to
exp(-12 * trailing-24h log return), capped at the 25% weight limit.
Hourly crypto returns mean-revert and cross-asset dispersion is wide,
so systematically trimming what just ran and adding to what just fell
harvests rebalancing return while staying invested — the property
that beat equal-weight buy-and-hold by $114 over the kit's 136-bar
dev window (see README for the backtest and its limits).

Mechanics, all deterministic (no clock, env or random):
- Rebalance every 6 bars; sells go out on the rebalance bar, buys on
  the next bar, because sell proceeds do not fund same-reply buys.
- Trades under 1.2% of equity are skipped (10 bps fee + 5 bps
  slippage + impact would eat them); min notional is $1.
- Drawdown guard: under 85% of peak equity, exposure drops to 60%
  (guardrail is 25% max drawdown).
- Warm-up bars only build history; no orders while warming up.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

LOOKBACK = 24          # hours of return history for the tilt
TILT = 12.0            # weight ~ exp(-TILT * trailing log return)
EXPOSURE = 0.97        # fraction of equity invested in normal times
GUARD_EXPOSURE = 0.60  # exposure under the drawdown guard
GUARD_LEVEL = 0.85     # equity / peak equity that trips the guard
MAX_WEIGHT = 0.25      # caps.max_weight_bps = 2500
REBALANCE_EVERY = 6    # bars between rebalances (sell leg, then buy leg)
MIN_TRADE_FRAC = 0.012  # skip trades smaller than this share of equity
MAX_SLIPPAGE_BPS = 150  # generous: dev pool depths make impact <1 bp

_history = {}          # symbol -> [close, ...] in arrival order
_pending = None        # target weights awaiting the buy leg
_peak_equity = 0
_orders_sent = 0       # guardrail floor: at least 8 trades must fill


def _target_weights(state):
    """Contrarian-tilted target weights for every symbol with a bar."""
    raw = {}
    for symbol in sorted(state.symbols):
        closes = _history.get(symbol, [])
        if len(closes) < 5 or closes[-1] <= 0:
            raw[symbol] = 1.0  # not enough history: neutral weight
            continue
        hours = min(LOOKBACK, len(closes) - 1)
        ret = math.log(closes[-1] / closes[-1 - hours])
        raw[symbol] = math.exp(max(-3.0, min(3.0, -TILT * ret)))
    exposure = EXPOSURE
    if _peak_equity and state.equity < GUARD_LEVEL * _peak_equity:
        exposure = GUARD_EXPOSURE
    # Cap at MAX_WEIGHT and redistribute the excess to uncapped assets
    # so total exposure stays at the target instead of leaking to cash.
    weights = {s: 0.0 for s in raw}
    pool = dict(raw)
    remaining = exposure
    while pool:
        total = sum(pool.values())
        capped = [s for s, w in pool.items()
                  if remaining * w / total > MAX_WEIGHT]
        if not capped:
            for s, w in pool.items():
                weights[s] = remaining * w / total
            break
        for s in capped:
            weights[s] = MAX_WEIGHT
            remaining -= MAX_WEIGHT
            del pool[s]
    return weights


def _min_trade(state):
    # Normal skip threshold; after bar 30, if fills so far could miss
    # the 8-trade guardrail, lower it so rebalances keep trading.
    if state.seq >= 30 and _orders_sent < 12:
        return 0.002 * state.equity
    return MIN_TRADE_FRAC * state.equity


def _sell_orders(state, target):
    orders = []
    for symbol in sorted(target):
        held = state.positions.get(symbol)
        if not held or held.qty <= 0:
            continue
        value = state.value(symbol, held.qty)
        excess = value - target[symbol] * state.equity
        if excess < _min_trade(state) or value <= 0:
            continue
        qty = min(held.qty, int(held.qty * excess / value))
        if qty > 0:
            orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                           "max_slippage_bps": MAX_SLIPPAGE_BPS})
    return orders


def _buy_orders(state, target):
    orders = []
    cash = state.cash
    for symbol in sorted(target):
        held = state.positions.get(symbol)
        value = state.value(symbol, held.qty) if held else 0
        want = int(target[symbol] * state.equity) - value
        room = state.weight_room(symbol)
        spend = min(want, room, cash)
        if spend < _min_trade(state):
            continue
        if spend < 2_000_000:  # $2 floor, above the $1 min notional
            continue
        orders.append({"side": "buy", "symbol": symbol,
                       "notional_quote_units": spend,
                       "max_slippage_bps": MAX_SLIPPAGE_BPS})
        cash -= spend
    return orders


def on_batch(state, batch):
    global _pending, _peak_equity, _orders_sent
    for bar in batch["bars"]:
        _history.setdefault(bar["symbol"], []).append(int(bar["c"]))
    _peak_equity = max(_peak_equity, state.equity)
    if state.warming_up:
        return []
    if _pending is not None:
        target, _pending = _pending, None
        orders = _buy_orders(state, target)
        _orders_sent += len(orders)
        return orders
    if state.seq % REBALANCE_EVERY == 0:
        target = _target_weights(state)
        sells = _sell_orders(state, target)
        _pending = target
        if sells:
            _orders_sent += len(sells)
            return sells
        # Nothing to sell (e.g. first bar): buy immediately instead of
        # wasting a bar, and clear the pending leg.
        _pending = None
        orders = _buy_orders(state, target)
        _orders_sent += len(orders)
        return orders
    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
