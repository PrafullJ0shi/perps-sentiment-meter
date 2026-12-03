"""Command line: python -m psm run | check | fetch-hl | score "some text"."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

from . import check, history, hl, meter, report
from .lexicon import score_text


def cmd_run(a) -> int:
    now = a.as_of or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    m = meter.build(a.raw, now)
    json.dump(m, open(f"{a.out}/meter_latest.json", "w"), indent=1)
    ctx = json.load(open(f"{a.raw}/hl_ctx_now.json"))
    rows = {c: d["detail"]["posts"]["rows"] for c, d in m["coins"].items()}
    md = report.build(m, ctx, rows)
    day = now[:10]
    open(f"{a.reports}/{day}-sol-hype.md", "w").write(md)
    open(f"{a.reports}/latest.md", "w").write(md)
    open("docs/posts-scored.md", "w").write(report.posts_table(m))
    added = history.append(m, f"{a.out}/history.jsonl")
    for c, d in m["coins"].items():
        n = d["detail"]["posts"]["n_posts"]
        print(f"{c:5s} meter {d['meter']:+6.1f}  {d['label']:8s} untested  (posts n={n}, word-count posts n={d['detail']['words']['n_posts_week']})")
    print(f"wrote {a.out}/meter_latest.json, {a.reports}/latest.md, history +{added}")
    return 0


def cmd_check(a) -> int:
    res = check.run(a.raw)
    json.dump(res, open(a.out, "w"), indent=1)
    open("docs/first-check.md", "w").write(report.first_check_md(res))
    for coin, v in res["coins"].items():
        for key, hs in v["signals"].items():
            for h, x in hs.items():
                s, o = x["sample"], x["holdout"]
                print(f"{coin} {key} {h:>3s}  sample n={s['n']} rho={s['rho']} p={s['p']} | holdout n={o['n']} rho={o['rho']} p={o['p']}")
    print(f"wrote {a.out}")
    return 0


def cmd_fetch(a) -> int:
    snap = hl.fetch(days=a.days, out_dir=a.raw)
    print("saved candles, funding and context at", snap["t"])
    return 0


def cmd_score(a) -> int:
    r = score_text(" ".join(a.text))
    print(json.dumps(r, indent=1))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="psm", description="Perps Sentiment Meter (read-only)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="build the meter and the report from data/raw")
    r.add_argument("--raw", default="data/raw")
    r.add_argument("--out", default="data")
    r.add_argument("--reports", default="reports")
    r.add_argument("--as-of", default=None, help="UTC time label, default now")
    r.set_defaults(fn=cmd_run)
    c = sub.add_parser("check", help="the preregistered first check")
    c.add_argument("--raw", default="data/raw")
    c.add_argument("--out", default="data/first_check.json")
    c.set_defaults(fn=cmd_check)
    f = sub.add_parser("fetch-hl", help="download Hyperliquid candles, funding and context (public API)")
    f.add_argument("--raw", default="data/raw")
    f.add_argument("--days", type=int, default=8)
    f.set_defaults(fn=cmd_fetch)
    s = sub.add_parser("score", help="score one text and show why")
    s.add_argument("text", nargs="+")
    s.set_defaults(fn=cmd_score)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
