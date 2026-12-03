"""Write the market read as plain Markdown from the meter file. Every number comes from data."""

from __future__ import annotations

import json

AS_WORDS = {"bullish": "leans bullish", "bearish": "leans bearish", "mixed": "is mixed"}
NAMES = {"posts": "Reach-weighted X posts", "words": "X word counts (bull vs bear words)", "news": "Headlines",
         "funding": "Funding rate position", "price": "24h price move", "herd": "Herd of Top Traders meter"}


def signed(x) -> str:
    return "n/a" if x is None else f"{x:+.1f}"


def coin_section(c: str, d: dict, ctx: dict, rows: list[dict]) -> str:
    sub, det = d["sub_scores"], d["detail"]
    fund_apr = float(ctx[c]["funding"]) * 24 * 365 * 100
    pr = det["posts"]
    lines = [f"## {c}: meter {d['meter']:+.1f}, {d['label']}", ""]
    lines.append(
        f"The meter {AS_WORDS[d['label']]} (labels start at plus or minus 30). Mark price {d['mark']:g}, "
        f"{det['price']['return_24h_pct']:+.2f}% over 24 hours. Open interest about ${d['open_interest_usd']/1e6:,.0f}M, "
        f"funding {float(ctx[c]['funding'])*100:.5f}% per hour ({fund_apr:+.1f}% a year, longs pay when positive).")
    lines.append("")
    lines.append("| Part | Score | Weight used | What it is made from |")
    lines.append("| --- | ---: | ---: | --- |")
    why = {
        "posts": f"{pr['n_posts']} posts from {pr['n_authors']} authors, {pr['n_spam']} given zero weight as spam, {pr['n_neutral']} with no scored word",
        "words": f"bullish-word share {det['words']['recent_bull_share']:.3f} over the last 6h vs {det['words']['week_mean']:.3f} for the week (z {det['words']['z']:+.2f}), {det['words']['n_posts_recent']:,} posts in the last 6h",
        "news": f"{det['news']['n']} headlines",
        "funding": f"funding at the {det['funding']['percentile_in_week']:.0f}th percentile of {det['funding']['n_hours']} hours",
        "price": f"close {det['price']['last_close']:g}",
        "herd": f"Herd label {det['herd'].get('label', 'n/a')}, {det['herd'].get('inputs_used', 'n/a')} inputs",
    }
    for k in ("posts", "words", "news", "funding", "price", "herd"):
        lines.append(f"| {NAMES[k]} | {signed(sub[k])} | {d['effective_weights'].get(k, 0):.2f} | {why[k]} |")
    lines.append("")
    lines.append("### What people are saying")
    lines.append("")
    top = sorted((r for r in rows if r["weight"] > 0 and r["hits"]), key=lambda r: -r["weight"] * abs(r["score"]))[:3]
    if top:
        for r in top:
            hits = ", ".join(f"{h['word']} ({h['weight']:+g})" for h in r["hits"])
            snippet = r["text"][:140].rstrip() + ("..." if len(r["text"]) > 140 else "")
            lines.append(f"- @{r['user']} ({r['followers']:,} followers, {r['likes']} likes), score {r['score']:+.1f} from {hits}: \"{snippet}\" [post]({r['url']})")
        lines.append("")
        lines.append("Texts are in `data/raw/x_posts_live.json` and every post's score is in `docs/posts-scored.md`.")
    else:
        lines.append("No post in the sample had a scored word and a non-zero weight.")
    lines.append("")
    lines.append("### Headlines")
    lines.append("")
    for n in det["news"].get("rows", []):
        lines.append(f"- {n['title']}, score {n['score']:+.1f}. [{n['url']}]({n['url']})")
    lines.append("")
    return "\n".join(lines)


def build(meter: dict, ctx: dict, posts_rows: dict[str, list[dict]]) -> str:
    when = meter["as_of_utc"]
    head = [f"# Market read, SOL and HYPE, as of {when}", "",
            "Read-only. Public data only. Not advice. The meter is **untested** (see `PREREGISTRATION.md` and `docs/first-check.md`).", "",
            "Sentiment is often a lagging signal: people talk after price moves. At extremes it can be a contrarian one. "
            "The first check on a week of data found no forward link, so treat the needle as a description of the mood, not a forecast.", ""]
    body = [coin_section(c, d, ctx, posts_rows[c]) for c, d in meter["coins"].items()]
    summary = ["## In one paragraph", ""]
    parts = []
    for c, d in meter["coins"].items():
        contrib = {k: d["effective_weights"][k] * v for k, v in d["sub_scores"].items() if v is not None}
        down = min(contrib, key=contrib.get)
        up = max(contrib, key=contrib.get)
        z = d["detail"]["words"]["z"]
        mood = "close to its weekly average" if abs(z) < 1 else ("unusually bullish" if z > 0 else "unusually bearish")
        parts.append(
            f"{c} reads {d['meter']:+.1f} ({d['label']}). The biggest pull down is {NAMES[down].lower()} ({signed(d['sub_scores'][down])}), "
            f"the biggest pull up is {NAMES[up].lower()} ({signed(d['sub_scores'][up])}). The bullish share of X talk is {mood} (z {z:+.2f}).")
    summary.append(" ".join(parts))
    summary.append("")
    return "\n".join(head + summary + body)


def posts_table(meter: dict) -> str:
    out = ["# Every post, scored", "",
           "One row per post in the live sample. `Weight` is reach times engagement with the spam rules applied (see `src/psm/posts.py`). "
           "Words fired are from `src/psm/lexicon.py`. Text is a light copy; the link opens the original.", ""]
    for c, d in meter["coins"].items():
        out += [f"## {c}", "", "| Author | Followers | Likes | Weight | Score | Words fired | Notes | Post |", "| --- | ---: | ---: | ---: | ---: | --- | --- | --- |"]
        for r in d["detail"]["posts"]["rows"]:
            hits = ", ".join(f"{h['word']} {h['weight']:+g}" for h in r["hits"]) or "none"
            notes = "; ".join(r["notes"]) or ""
            out.append(f"| @{r['user']} | {r['followers']:,} | {r['likes']} | {r['weight']:.2f} | {r['score']:+.1f} | {hits} | {notes} | [link]({r['url']}) |")
        out.append("")
    return "\n".join(out)


def _f(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def passes(x: dict) -> bool:
    """The bar written in PREREGISTRATION.md: same sign, both p below 0.05, rule positive after cost in both parts."""
    s, h = x["sample"], x["holdout"]
    if s["rho"] is None or h["rho"] is None or s["rule"] is None or h["rule"] is None:
        return False
    if s["rho"] * h["rho"] <= 0 or s["p"] >= 0.05 or h["p"] >= 0.05:
        return False
    sn, hn = s["rule"]["mean_net_pct"], h["rule"]["mean_net_pct"]
    return sn is not None and hn is not None and sn > 0 and hn > 0


def first_check_md(res: dict) -> str:
    names = {"A": "A, talk (bull share of X posts)", "B": "B, positioning (funding percentile)", "C": "C, blend of A and B"}
    out = ["# First check: sentiment against forward returns", "",
           "Run by `psm check` exactly as written in [PREREGISTRATION.md](../PREREGISTRATION.md). 143 whole hours, 27 Nov 19:00 to 3 Dec 18:00 UTC. "
           "Sample is the first 96 hours, holdout the rest. rho is Spearman. p is a circular-shift permutation test (2,000 shifts). "
           f"Rule: long above +50, short below -50, flat otherwise, round-trip cost {res['cost_round_trip']*100:.2f}%.", ""]
    total, passed = 0, 0
    for coin, v in res["coins"].items():
        out += [f"## {coin}", "",
                "| Signal | Horizon | Sample n | rho | p | Hit rate | Holdout n | rho | p | Hit rate | Rule net % (sample / holdout, active hours) |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
        for key, hs in v["signals"].items():
            for h, x in hs.items():
                s, o = x["sample"], x["holdout"]
                def rule(z):
                    r = z.get("rule")
                    return "none" if not r or r["mean_net_pct"] is None else f"{r['mean_net_pct']:+.2f} ({r['n_active']})"
                out.append(f"| {names[key]} | {h} | {s['n']} | {_f(s['rho'])} | {_f(s['p'])} | {_f(s.get('hit'), 2)} | {o['n']} | {_f(o['rho'])} | {_f(o['p'])} | {_f(o.get('hit'), 2)} | {rule(s)} / {rule(o)} |")
                total += 1
                passed += passes(x)
        out += ["", "Does the talk follow price? Spearman between the signal and the log return over the 4 hours ending at the signal hour:", "",
                "| Signal | n | rho | p |", "| --- | ---: | ---: | ---: |"]
        for key, x in v["lag"].items():
            out.append(f"| {names[key]} | {x['n']} | {x['rho_vs_past_4h']:+.3f} | {x['p']:.3f} |")
        out.append("")
    out += ["## Verdict", "",
            f"{passed} of {total} coin, signal and horizon combinations met the preregistered bar (same sign in sample and holdout, both p below 0.05, rule positive after cost in both). "]
    cells = [(coin, key, h, part, x[part]) for coin, v in res["coins"].items() for key, hs in v["signals"].items() for h, x in hs.items() for part in ("sample", "holdout")]
    low = [(c, k, h, part) for c, k, h, part, z in cells if z["p"] is not None and z["p"] < 0.05]
    lags = [(coin, key, x["rho_vs_past_4h"], x["p"]) for coin, v in res["coins"].items() for key, x in v["lag"].items() if x["p"] < 0.05]
    if passed == 0:
        out.append("**No relationship found** between these sentiment signals and forward returns at 1h, 4h or 24h.")
    out.append(f"{len(low)} of {len(cells)} sample and holdout cells have a permutation p-value under 0.05 on their own"
               + (": " + ", ".join(f"{c} {k} {h} {part}" for c, k, h, part in low) if low else "")
               + f". With {len(cells)} cells, about {len(cells) * 0.05:.0f} would be expected by chance.")
    if lags:
        out.append("")
        out.append("Backward-looking: " + "; ".join(f"{c} signal {k} against the past 4h return, rho {r:+.2f}, p {p:.3f}" for c, k, r, p in lags)
                   + ". That is the shape a lagging signal has (it follows price), but it was not part of the pass bar and 4 such comparisons were made.")
    out += ["", "What this does not say: it does not show sentiment is useless. Six days, one sell-off, hourly overlapping returns and crude word counts "
            "are a weak test. The live meter has more inputs than this check could grade and stays labelled untested.", ""]
    return "\n".join(out)
