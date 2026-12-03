"""Read-only Hyperliquid public info API. No keys, no orders."""

from __future__ import annotations

import json
import time
import urllib.request

URL = "https://api.hyperliquid.xyz/info"


def _post(body: dict) -> object:
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch(coins=("SOL", "HYPE"), days: int = 8, out_dir: str = "data/raw") -> dict:
    """Save hourly candles, hourly funding and the current market context."""
    end = int(time.time() * 1000)
    start = end - days * 86400 * 1000
    for c in coins:
        candles = _post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1h", "startTime": start, "endTime": end}})
        funding = _post({"type": "fundingHistory", "coin": c, "startTime": start, "endTime": end})
        json.dump(candles, open(f"{out_dir}/hl_candles_{c}.json", "w"))
        json.dump(funding, open(f"{out_dir}/hl_funding_{c}.json", "w"))
    meta = _post({"type": "metaAndAssetCtxs"})
    ctx = {u["name"]: x for u, x in zip(meta[0]["universe"], meta[1])}
    snap = {"t": end, **{c: ctx[c] for c in coins}}
    json.dump(snap, open(f"{out_dir}/hl_ctx_now.json", "w"))
    return snap


def load_candles(coin: str, raw: str = "data/raw") -> list[dict]:
    rows = json.load(open(f"{raw}/hl_candles_{coin}.json"))
    return [{"t": r["t"], "close": float(r["c"])} for r in rows]


def load_funding(coin: str, raw: str = "data/raw") -> list[dict]:
    rows = json.load(open(f"{raw}/hl_funding_{coin}.json"))
    return [{"t": r["time"], "rate": float(r["fundingRate"])} for r in rows]
