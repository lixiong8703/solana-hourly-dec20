"""Synthetic harness feed: order shape + determinism. python3 test_entry.py"""

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SYMS = ["FARTCOIN", "JITOSOL", "POPCAT", "RAY", "SOL", "WETH", "WIF"]
USDC = 1_000_000


def feed(bars=40):
    hello = {
        "type": "hello", "protocol": "agent-fun/bars-replay/v1", "seed": "7",
        "symbols": [{"symbol": s, "mint": "x", "price_scale": 6,
                     "qty_scale": 6} for s in SYMS],
        "capital": {"quote": "USDC", "quote_scale": 6,
                    "quote_units": str(10_000 * USDC)},
        "bar_interval": "1h", "first_close_ms": 1_767_229_200_000,
        "caps": {"max_open_positions": 10, "max_orders_per_bar": 16,
                 "max_weight_bps": 2500, "shorts": False, "leverage": False},
        "fees": {"fee_bps": 10, "slippage_bps": 5,
                 "min_notional_quote_units": str(USDC)},
        "latency_bars": 1,
    }
    msgs = [hello]
    for seq in range(bars):
        bar_list = []
        for k, s in enumerate(SYMS):
            price = int(100 * USDC * (1 + 0.01 * ((seq * (k + 2)) % 7 - 3)))
            bar_list.append({
                "symbol": s, "t": 1_767_229_200_000 + seq * 3_600_000,
                "o": str(price), "h": str(price), "l": str(price),
                "c": str(price), "v": None,
                "o_depth": [str(5_000_000 * USDC)],
                "c_depth": [str(5_000_000 * USDC)]})
        msgs.append({
            "type": "batch", "seq": seq,
            "t": 1_767_229_200_000 + seq * 3_600_000,
            "bars": bar_list, "fills": [],
            "account": {"cash_quote_units": str(10_000 * USDC),
                        "positions": [],
                        "equity_quote_units": str(10_000 * USDC)}})
    msgs.append({"type": "done", "seq": bars, "reason": "end_of_data",
                 "account": {"cash_quote_units": str(10_000 * USDC),
                             "positions": [],
                             "equity_quote_units": str(10_000 * USDC)}})
    return "".join(json.dumps(m) + "\n" for m in msgs)


def main():
    hashes, orders = [], 0
    for _ in range(2):
        out = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                             input=feed(), capture_output=True, text=True,
                             check=True)
        hashes.append(hashlib.sha256(out.stdout.encode()).hexdigest())
        orders = 0
        for line in out.stdout.strip().splitlines():
            reply = json.loads(line)
            assert len(reply["orders"]) <= 16
            for order in reply["orders"]:
                assert order["symbol"] in SYMS
                assert order["side"] in ("buy", "sell")
                orders += 1
    assert hashes[0] == hashes[1], "two runs differ"
    assert orders >= 8, f"only {orders} orders"
    print(f"OK {orders} orders over 40 synthetic bars sha256={hashes[0]}")


if __name__ == "__main__":
    main()
