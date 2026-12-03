"""The first check, exactly as written in PREREGISTRATION.md."""

from __future__ import annotations

import json
import math
import random
import statistics

from . import hl

HORIZONS = (1, 4, 24)
COST = 0.0011          # round trip: 2 x 0.045% taker fee + 0.01% slippage
SAMPLE_HOURS = 96
SHIFTS = 2000
THRESHOLD = 50.0


def ranks(x: list[float]) -> list[float]:
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a: list[float], b: list[float]) -> float:
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db) if da and db else 0.0


def spearman(a: list[float], b: list[float]) -> float:
    return pearson(ranks(a), ranks(b))


def perm_p(sig: list[float], ret: list[float], shifts: int = SHIFTS, seed: int = 7) -> float:
    """Circular-shift permutation test, two-sided on |rho|."""
    n = len(sig)
    if n < 10:
        return float("nan")
    rs, rr = ranks(sig), ranks(ret)
    obs = abs(pearson(rs, rr))
    rng = random.Random(seed)
    cand = list(range(1, n))
    picks = [rng.choice(cand) for _ in range(shifts)]
    hits = sum(1 for k in picks if abs(pearson(rs[k:] + rs[:k], rr)) >= obs)
    return (hits + 1) / (shifts + 1)


def hit_rate(sig: list[float], ret: list[float]) -> tuple[float | None, int]:
    pairs = [(s, r) for s, r in zip(sig, ret) if s != 0 and r != 0]
    if not pairs:
        return None, 0
    return sum(1 for s, r in pairs if (s > 0) == (r > 0)) / len(pairs), len(pairs)


def build_series(coin: str, raw: str) -> dict:
    counts = json.load(open(f"{raw}/x_counts.json"))
    start_ms = int(__import__("datetime").datetime.fromisoformat(counts["start_utc"].replace("Z", "+00:00")).timestamp() * 1000)
    bull = counts["series"][f"{coin}_bull"][:-1]   # the last bucket is a partial hour
    bear = counts["series"][f"{coin}_bear"][:-1]
    n = len(bull)
    ratio = [b / (b + r) if b + r else 0.5 for b, r in zip(bull, bear)]
    smooth = [statistics.mean(ratio[max(0, i - 2):i + 1]) for i in range(n)]
    mu, sd = statistics.mean(smooth), statistics.pstdev(smooth)
    z = [(x - mu) / sd for x in smooth]
    a = [100 * math.tanh(v / 2) for v in z]
    candles = {c["t"]: c["close"] for c in hl.load_candles(coin, raw)}
    funding = {round(f["t"] / 3600000): f["rate"] for f in hl.load_funding(coin, raw)}
    hour_ms = 3600000
    times = [start_ms + i * hour_ms for i in range(n)]
    close = [candles.get(t) for t in times]  # candle opening at t closes at t + 1h, same hour as bucket i
    fr = [funding.get(round(t / hour_ms)) for t in times]
    allf = sorted(f["rate"] for f in hl.load_funding(coin, raw))
    def pct(x):
        lo = sum(1 for v in allf if v < x)
        eq = sum(1 for v in allf if v == x)
        return (lo + 0.5 * eq) / len(allf)
    b = [(pct(x) - 0.5) * 200 if x is not None else None for x in fr]
    c = [(x + y) / 2 if y is not None else None for x, y in zip(a, b)]
    return {"times": times, "close": close, "A": a, "B": b, "C": c, "z": z}


def fwd(close: list, i: int, h: int):
    if i + h < len(close) and close[i] and close[i + h]:
        return math.log(close[i + h] / close[i])
    return None


def back(close: list, i: int, h: int = 4):
    if i - h >= 0 and close[i] and close[i - h]:
        return math.log(close[i] / close[i - h])
    return None


def evaluate(series: dict, key: str, h: int, lo: int, hi: int) -> dict:
    sig, ret = [], []
    for i in range(lo, hi):
        s, r = series[key][i], fwd(series["close"], i, h)
        if s is not None and r is not None:
            sig.append(s)
            ret.append(r)
    out = {"n": len(sig)}
    if len(sig) < 10:
        return out | {"rho": None, "p": None, "hit": None, "rule": None}
    hr, nh = hit_rate(sig, ret)
    active = [(1 if s > THRESHOLD else -1, r) for s, r in zip(sig, ret) if abs(s) > THRESHOLD]
    gross = [d * r for d, r in active]
    out.update({
        "rho": round(spearman(sig, ret), 3), "p": round(perm_p(sig, ret), 3),
        "hit": None if hr is None else round(hr, 3), "hit_n": nh,
        "rule": {"n_active": len(active),
                 "mean_gross_pct": round(100 * statistics.mean(gross), 3) if gross else None,
                 "mean_net_pct": round(100 * (statistics.mean(gross) - COST), 3) if gross else None},
    })
    return out


def run(raw: str = "data/raw", coins=("SOL", "HYPE")) -> dict:
    res = {"cost_round_trip": COST, "sample_hours": SAMPLE_HOURS, "shifts": SHIFTS, "coins": {}}
    for coin in coins:
        s = build_series(coin, raw)
        n = len(s["close"])
        usable = [i for i in range(n) if s["close"][i] is not None]
        first = usable[0]
        split = first + SAMPLE_HOURS
        res["coins"][coin] = {"hours": n, "first_aligned": first, "split_index": split, "signals": {}, "lag": {}}
        for key in ("A", "B", "C"):
            res["coins"][coin]["signals"][key] = {
                f"{h}h": {"sample": evaluate(s, key, h, first, split), "holdout": evaluate(s, key, h, split, n),
                          "all": evaluate(s, key, h, first, n)} for h in HORIZONS}
        # does the talk follow price? rho(signal now, return over the 4 hours before now)
        for key in ("A", "B"):
            sig, ret = [], []
            for i in range(first, n):
                bk = back(s["close"], i)
                if s[key][i] is not None and bk is not None:
                    sig.append(s[key][i]); ret.append(bk)
            res["coins"][coin]["lag"][key] = {"n": len(sig), "rho_vs_past_4h": round(spearman(sig, ret), 3), "p": round(perm_p(sig, ret), 3)}
    return res
