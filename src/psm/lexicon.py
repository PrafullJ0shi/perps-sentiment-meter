"""A small word list with weights, and the rules that turn text into a score.

Every post score can be explained: `score_text` returns the words that fired,
their weights and any rule that changed them. Nothing else is used. There is
no model and no hidden state.
"""

from __future__ import annotations

import math
import re

# Weights run from -3 (very bearish) to +3 (very bullish).
WORDS: dict[str, float] = {
    # bullish
    "bullish": 3, "moon": 2, "mooning": 2, "breakout": 2, "rally": 2, "rallies": 2,
    "rebound": 1.5, "rebounds": 1.5, "recovery": 1.5, "recovers": 1.5, "surge": 2,
    "surges": 2, "soar": 2, "soars": 2, "pump": 1, "pumps": 1, "ath": 2.5, "record": 1.5,
    "accumulate": 2, "accumulating": 2, "accumulation": 1.5, "buy": 1, "buying": 1,
    "bought": 1, "long": 0.5, "longs": 0.5, "upside": 1.5, "strong": 1, "strength": 1,
    "growth": 1, "growing": 1, "adoption": 1, "inflow": 1.5, "inflows": 1.5, "upgrade": 1,
    "gain": 1, "gains": 1, "gained": 1, "up": 0.5, "higher": 1, "support": 0.5,
    "bounce": 1, "bounces": 1, "uptrend": 2, "undervalued": 1.5, "buyback": 1.5,
    "buybacks": 1.5, "profit": 1, "profits": 1, "win": 1, "winning": 1, "optimistic": 2,
    "confident": 1.5, "bull": 2, "bulls": 2, "boom": 1.5, "outperform": 1.5,
    "outperforms": 1.5, "leads": 1, "pulling": 0.5, "extraordinary": 1, "impressive": 1.5,
    "resilient": 1.5, "resilience": 1.5, "institutional": 0.5, "etf": 0.5,
    # bearish
    "bearish": -3, "dump": -2, "dumps": -2, "dumping": -2, "crash": -2.5, "crashed": -2.5,
    "crashes": -2.5, "plunge": -2, "plunges": -2, "plunging": -2, "slump": -2, "slumps": -2,
    "slide": -1.5, "slides": -1.5, "fall": -1.5, "falls": -1.5,
    "fell": -1.5, "falling": -1.5, "drop": -1.5, "drops": -1.5, "dropped": -1.5,
    "decline": -1.5, "decrease": -1.5, "decreases": -1.5, "decreased": -1.5, "declines": -1.5, "declined": -1.5, "down": -1, "lower": -1,
    "sell": -1, "selling": -1, "sold": -1, "selloff": -2, "sell-off": -2, "short": -0.5,
    "shorts": -0.5, "liquidated": -2, "liquidations": -1.5, "liquidation": -1.5,
    "rekt": -2.5, "breakdown": -2, "downside": -1.5, "weak": -1, "weakness": -1.5,
    "outflow": -1.5, "outflows": -1.5, "fear": -2, "fears": -2, "scared": -1.5,
    "risk": -0.5, "risks": -0.5, "threat": -1.5, "warning": -1.5, "bear": -2,
    "bears": -2, "bearmarket": -2, "downtrend": -2, "overvalued": -1.5, "loss": -1.5,
    "losses": -1.5, "lose": -1, "lost": -1, "worry": -1, "worried": -1,
    "uncertain": -1, "uncertainty": -1, "negative": -1.5, "failed": -1, "fail": -1,
    "hack": -2, "hacked": -2, "exploit": -2, "outage": -2, "scam": -2, "rug": -2.5,
    "bleed": -1.5, "bleeding": -1.5, "capitulation": -2, "stalled": -1, "stall": -1,
    "bust": -2, "trailing": -0.5, "trails": -0.5, "unlock": -0.5, "unlocks": -0.5,
}

NEGATORS = {"not", "no", "never", "without", "isn't", "wasn't", "don't", "doesn't",
            "didn't", "won't", "cannot", "can't", "hardly", "neither", "nor"}

URL = re.compile(r"https?://\S+")
TOKEN = re.compile(r"[a-z][a-z'\-]*")


def tokens(text: str) -> list[str]:
    text = URL.sub(" ", text.lower().replace("&amp;", "&"))
    return TOKEN.findall(text)


def score_text(text: str) -> dict:
    """Score one text from -100 to +100 and say why.

    Rules, in order:
    1. each word in WORDS adds its weight;
    2. a negator in the 3 words before a hit flips it and shrinks it to 80%;
    3. a text with a question mark counts half;
    4. the sum goes through tanh(sum / 2.5) * 100 so a long text cannot run away.
    """
    toks = tokens(text)
    hits = []
    raw = 0.0
    for i, t in enumerate(toks):
        w = WORDS.get(t)
        if w is None:
            continue
        negated = any(p in NEGATORS for p in toks[max(0, i - 3):i])
        if negated:
            w = -0.8 * w
        hits.append({"word": t, "weight": round(w, 2), "negated": negated})
        raw += w
    rules = []
    if "?" in text and hits:
        raw *= 0.5
        rules.append("question mark: halved")
    score = round(math.tanh(raw / 2.5) * 100, 1)
    return {"score": score, "raw": round(raw, 2), "hits": hits, "rules": rules, "n_tokens": len(toks)}
