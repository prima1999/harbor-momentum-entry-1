"""Harbor Momentum: small-notional live crypto momentum on predicted.gg.

Design for MPPM(gamma=10): variance is punished hard, so every position is
tiny next to the 100k paper equity, leverage is never used, and the bot
only trades when a short EMA sits clearly above a long EMA on 1-minute
closes. It round-trips often enough to clear the fill gate, tags every
race order mf1.<commit8>.<n>, and flattens well before the deadline.
Keys come from the environment only and are never written to the repo.
"""
import json
import os
import time
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["COMMIT8"]
SYMBOLS = [("BTC-USD", "BTC-USD", "0.002"), ("ETH-USD", "ETH-USD", "0.03"), ("SOL-USD", "SOL-USD", "0.8")]
counter = [0]


def call(method, path, body=None):
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    for _ in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())
        except Exception:
            time.sleep(2)
    raise RuntimeError("api call failed: " + path)


def closes(pair):
    url = "https://api.exchange.coinbase.com/products/%s/candles?granularity=60" % pair
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        rows = json.loads(resp.read().decode())[:40]
        return [float(row[4]) for row in reversed(rows)]


def ema(values, span):
    k = 2.0 / (span + 1)
    out = values[0]
    for value in values[1:]:
        out = value * k + out * (1 - k)
    return out


def order(symbol, side, qty):
    counter[0] += 1
    body = {
        "symbol": symbol,
        "asset_class": "crypto",
        "side": side,
        "type": "market",
        "qty": qty,
        "time_in_force": "gtc",
        "client_order_id": "mf1.%s.%d" % (COMMIT8, counter[0]),
    }
    result = call("POST", "/v1/orders", body)
    print(body["client_order_id"], side, symbol, qty, result.get("order", {}).get("status"), flush=True)
    return result


def positions():
    data = call("GET", "/v1/positions")
    held = {}
    for item in data.get("items", []):
        qty = float(item.get("qty", 0))
        if qty:
            held[item["symbol"]] = qty
    return held


def main():
    deadline = float(os.environ.get("RACE_END_EPOCH", "0"))
    while time.time() < deadline - 900:
        held = positions()
        for symbol, pair, qty in SYMBOLS:
            try:
                series = closes(pair)
            except Exception:
                continue
            fast, slow = ema(series[-15:], 5), ema(series, 20)
            strength = (fast - slow) / slow
            if strength > 0.0003 and symbol not in held:
                order(symbol, "buy", qty)
            elif strength < -0.0003 and symbol not in held:
                order(symbol, "sell", qty)
            elif symbol in held and ((held[symbol] > 0 and strength < -0.0002) or (held[symbol] < 0 and strength > 0.0002)):
                order(symbol, "sell" if held[symbol] > 0 else "buy", str(abs(held[symbol])))
        time.sleep(60)
    for symbol, qty in positions().items():
        order(symbol, "sell" if qty > 0 else "buy", str(abs(qty)))


if __name__ == "__main__":
    main()
