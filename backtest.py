"""Local backtest on the kit dev window (not run by the grader).

Usage: python3 backtest.py <kit-dir>   # kit-dir holds dataset/bars/
Approximates fills at next-bar open with 15 bps total cost
(10 fee + 5 slippage; pool impact at these sizes is <1 bp on the
dev depths). Mirrors main.py: 97% invested, exp(-12*ret24) tilt,
25% cap, rebalance every 6 bars, 1.2% min-trade skip.
"""
import gzip, json, math, os, sys

SYMS = ["FARTCOIN", "JITOSOL", "POPCAT", "RAY", "SOL", "WETH", "WIF"]


def load(kit):
    data = {}
    for s in SYMS:
        path = os.path.join(kit, "dataset", "bars", s + ".ndjson.gz")
        data[s] = [json.loads(l) for l in gzip.open(path, "rt")]
    return data


def run(data, start=0, end=None):
    closes = {s: [int(r["c"]) for r in data[s]] for s in SYMS}
    opens = {s: [int(r["o"]) for r in data[s]] for s in SYMS}
    n = end or min(len(v) for v in data.values())
    cash, pos, trades = 10000.0, {s: 0.0 for s in SYMS}, 0
    peak = maxdd = 0.0
    def equity(i):
        return cash + sum(pos[s] * closes[s][i] / closes[s][0] for s in SYMS)
    for i in range(start, n - 1):
        eq = equity(i)
        peak = max(peak, eq)
        maxdd = min(maxdd, eq / peak - 1)
        if i % 6:
            continue
        raw = {}
        for s in SYMS:
            h = min(24, i)
            ret = math.log(closes[s][i] / closes[s][i - h]) if h >= 4 else 0.0
            raw[s] = math.exp(-12 * ret)
        tot = sum(raw.values())
        expo = 0.60 if eq < 0.85 * peak else 0.97
        for s in SYMS:
            target = min(0.25, expo * raw[s] / tot) * eq
            cur = pos[s] * opens[s][i + 1] / closes[s][0]
            diff = target - cur
            if abs(diff) < 0.012 * eq:
                continue
            cash -= diff + abs(diff) * 0.0015
            pos[s] += diff / (opens[s][i + 1] / closes[s][0])
            trades += 1
    pnl = equity(n - 1) - 10000
    bh = sum(10000 / 7 * closes[s][n - 1] / closes[s][start]
             for s in SYMS) - 10000
    return pnl, bh, trades, maxdd


if __name__ == "__main__":
    data = load(sys.argv[1] if len(sys.argv) > 1 else ".")
    n = min(len(v) for v in data.values())
    for label, a, b in (("full", 0, n), ("first half", 0, n // 2),
                        ("second half", n // 2, n)):
        pnl, bh, trades, dd = run(data, a, b)
        print(f"{label}: pnl ${pnl:+.0f}  buy-and-hold ${bh:+.0f}  "
              f"excess ${pnl - bh:+.0f}  trades {trades}  maxdd {dd:.1%}")
