"""Append-only history of meter readings, so the meter can be graded later."""

from __future__ import annotations

import json


def append(meter: dict, path: str = "data/history.jsonl") -> int:
    n = 0
    seen = set()
    try:
        for line in open(path):
            r = json.loads(line)
            seen.add((r["as_of_utc"], r["coin"]))
    except FileNotFoundError:
        pass
    with open(path, "a") as f:
        for c, d in meter["coins"].items():
            if (meter["as_of_utc"], c) in seen:
                continue
            f.write(json.dumps({"as_of_utc": meter["as_of_utc"], "coin": c, "meter": d["meter"], "label": d["label"],
                                "sub_scores": d["sub_scores"], "mark": d["mark"]}) + "\n")
            n += 1
    return n
