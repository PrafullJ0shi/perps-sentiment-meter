"""Reach weighting and spam discounts for a set of X posts."""

from __future__ import annotations

import math
import re
from collections import defaultdict

from .lexicon import score_text

CONTRACT = re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b|\b0x[a-fA-F0-9]{40}\b|\bCA\s*[:=]", re.I)
GIVEAWAY = re.compile(r"airdrop|whitelist|giveaway|free\s*crypto|free\s*solana|signals", re.I)
HASHTAG = re.compile(r"#\w+")


def spam_flags(post: dict) -> list[str]:
    flags = []
    text = post["text"]
    if CONTRACT.search(text):
        flags.append("contract address or CA line")
    if GIVEAWAY.search(text):
        flags.append("airdrop, whitelist or signals pitch")
    if post["followers"] < 20:
        flags.append("author has under 20 followers")
    return flags


def reach_weight(post: dict) -> float:
    reach = math.log10(10 + post["followers"])
    engage = 1 + math.log10(1 + post["likes"] + 2 * post["reposts"] + post["replies"])
    return reach * engage


def score_posts(posts: list[dict]) -> dict:
    """Score each post, weight it, and return the reach-weighted mean.

    Weight = log10(10 + followers) * (1 + log10(1 + likes + 2 * reposts + replies)).
    A spam flag sets the weight to 0. Five or more hashtags multiply it by 0.3.
    Posts by one author share one voice: their weights are divided by how many
    posts that author has in the sample. Posts with no word from the list score
    0 and stay in the mean, so a quiet sample pulls the number toward 0.
    """
    rows = []
    per_author: dict[str, int] = defaultdict(int)
    for p in posts:
        per_author[p["user"]] += 1
    for p in posts:
        s = score_text(p["text"])
        flags = spam_flags(p)
        w = reach_weight(p)
        notes = list(flags)
        if flags:
            w = 0.0
        if len(HASHTAG.findall(p["text"])) >= 5 and not flags:
            w *= 0.3
            notes.append("5 or more hashtags: weight x0.3")
        if per_author[p["user"]] > 1 and w:
            w /= per_author[p["user"]]
            notes.append(f"{per_author[p['user']]} posts by this author: weight divided")
        rows.append({
            "id": p["id"], "user": p["user"], "url": p["url"], "followers": p["followers"],
            "likes": p["likes"], "reposts": p["reposts"], "replies": p["replies"],
            "text": p["text"], "score": s["score"], "hits": s["hits"], "rules": s["rules"],
            "weight": round(w, 3), "notes": notes,
        })
    wsum = sum(r["weight"] for r in rows)
    mean = sum(r["weight"] * r["score"] for r in rows) / wsum if wsum else None
    return {
        "mean": None if mean is None else round(mean, 1),
        "n_posts": len(rows),
        "n_spam": sum(1 for r in rows if r["weight"] == 0.0),
        "n_scored": sum(1 for r in rows if r["hits"]),
        "n_neutral": sum(1 for r in rows if not r["hits"]),
        "n_authors": len(per_author),
        "rows": rows,
    }
