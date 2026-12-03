"""Combine the sub-scores into one meter from -100 (bearish) to +100 (bullish)."""

from __future__ import annotations

import json
import math
import statistics

from . import hl
from .lexicon import score_text
from .posts import score_posts

# Written down once. If an input has no data this run, the rest are re-scaled to add to 1.
WEIGHTS = {
    "posts": 0.20,    # reach-weighted lexicon score of a sample of X posts
    "words": 0.15,    # share of bullish-word posts among bull/bear-word posts, last 6 hours vs the week
    "news": 0.10,     # lexicon score of headlines
    "funding": 0.10,  # where the funding rate sits in its own week (crowd positioning)
    "price": 0.15,    # 24h price move
    "herd": 0.30,     # Herd of Top Traders meter (verified wallets' positions)
}
LABEL = {"bullish": 30.0, "bearish": -30.0}
EXTREME = 60.0


def tanh100(x: float) -> float:
    return math.tanh(x) * 100


def words_score(counts: dict, coin: str, recent_hours: int = 6) -> tuple[float | None, dict]:
    bull = counts["series"][f"{coin}_bull"]
    bear = counts["series"][f"{coin}_bear"]
    ratio = [b / (b + r) if (b + r) else 0.5 for b, r in zip(bull, bear)][:-1]  # last bucket is partial
    mu, sd = statistics.mean(ratio), statistics.pstdev(ratio)
    recent = statistics.mean(ratio[-recent_hours:])
    z = (recent - mu) / sd if sd else 0.0
    n_recent = sum(bull[-recent_hours - 1:-1]) + sum(bear[-recent_hours - 1:-1])
    return round(tanh100(z / 2), 1), {
        "recent_bull_share": round(recent, 4), "week_mean": round(mu, 4), "week_sd": round(sd, 4),
        "z": round(z, 2), "n_posts_recent": n_recent, "n_posts_week": sum(bull) + sum(bear)}


def news_score(news: dict, coin: str) -> tuple[float | None, dict]:
    items = [i for i in news["items"] if i["coin"] == coin]
    rows = [{"title": i["title"], "url": i["url"], **score_text(i["title"])} for i in items]
    if not rows:
        return None, {"n": 0}
    mean = statistics.mean(r["score"] for r in rows)
    return round(mean, 1), {"n": len(rows), "rows": [{k: r[k] for k in ("title", "url", "score", "hits")} for r in rows]}


def funding_score(coin: str, ctx: dict, raw: str) -> tuple[float | None, dict]:
    hist = [f["rate"] for f in hl.load_funding(coin, raw)]
    now = float(ctx[coin]["funding"])
    pct = 100 * (sum(1 for x in hist if x < now) + 0.5 * sum(1 for x in hist if x == now)) / len(hist)
    return round((pct - 50) * 2, 1), {"funding_hourly_pct": round(now * 100, 5), "percentile_in_week": round(pct, 1), "n_hours": len(hist)}


def price_score(coin: str, raw: str) -> tuple[float | None, dict]:
    c = hl.load_candles(coin, raw)[:-1]  # drop the candle still forming
    ret = c[-1]["close"] / c[-25]["close"] - 1
    return round(tanh100(ret / 0.05), 1), {"return_24h_pct": round(ret * 100, 2), "last_close": c[-1]["close"]}


def herd_score(herd: dict | None, coin: str) -> tuple[float | None, dict]:
    if not herd or coin not in herd["coins"]:
        return None, {}
    h = herd["coins"][coin]
    return float(h["score"]), {"label": h["label"], "inputs_used": h["inputs_used"], "built_at_ist": herd["built_at_ist"]}


def combine(scores: dict[str, float | None], weights: dict[str, float] = WEIGHTS) -> tuple[float, dict]:
    used = {k: w for k, w in weights.items() if scores.get(k) is not None}
    tot = sum(used.values())
    eff = {k: w / tot for k, w in used.items()}
    value = sum(eff[k] * scores[k] for k in eff)
    return round(value, 1), {k: round(v, 3) for k, v in eff.items()}


def label(value: float) -> str:
    if value >= LABEL["bullish"]:
        return "bullish"
    if value <= LABEL["bearish"]:
        return "bearish"
    return "mixed"


def build(raw: str, now_utc: str, coins=("SOL", "HYPE")) -> dict:
    posts_all = json.load(open(f"{raw}/x_posts_live.json"))
    counts = json.load(open(f"{raw}/x_counts.json"))
    news = json.load(open(f"{raw}/news_live.json"))
    ctx = json.load(open(f"{raw}/hl_ctx_now.json"))
    try:
        herd = json.load(open(f"{raw}/herd_meter.json"))
    except FileNotFoundError:
        herd = None
    out = {"as_of_utc": now_utc, "status": "untested: see PREREGISTRATION.md and docs/first-check.md",
           "weights": WEIGHTS, "label_thresholds": LABEL, "coins": {}}
    for c in coins:
        ps = score_posts([p for p in posts_all["posts"] if p["coin"] == c])
        sub, detail = {}, {}
        sub["posts"], detail["posts"] = ps["mean"], {k: v for k, v in ps.items() if k not in ("mean",)}
        sub["words"], detail["words"] = words_score(counts, c)
        sub["news"], detail["news"] = news_score(news, c)
        sub["funding"], detail["funding"] = funding_score(c, ctx, raw)
        sub["price"], detail["price"] = price_score(c, raw)
        sub["herd"], detail["herd"] = herd_score(herd, c)
        value, eff = combine(sub)
        out["coins"][c] = {
            "meter": value, "label": label(value), "extreme": abs(value) >= EXTREME,
            "sub_scores": sub, "effective_weights": eff, "detail": detail,
            "open_interest_usd": round(float(ctx[c]["openInterest"]) * float(ctx[c]["markPx"])),
            "mark": float(ctx[c]["markPx"]),
        }
    return out
