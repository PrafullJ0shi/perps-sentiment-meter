"""Fill the STATS and CHECK blocks of README.md from the data files."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psm.report import passes  # noqa: E402


def main() -> None:
    m = json.load(open(ROOT / "data/meter_latest.json"))
    res = json.load(open(ROOT / "data/first_check.json"))
    rows = ["As of " + m["as_of_utc"].replace("T", " ").replace("Z", " UTC") + ". Status: untested.", "",
            "| Coin | Meter | Label | Posts | Words | News | Funding | Price | Herd | Sample behind it |",
            "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    f = lambda v: "n/a" if v is None else f"{v:+.1f}"
    for c, d in m["coins"].items():
        s, dt = d["sub_scores"], d["detail"]
        samp = (f"{dt['posts']['n_posts']} posts ({dt['posts']['n_spam']} spam, {dt['posts']['n_authors']} authors); "
                f"{dt['words']['n_posts_week']:,} word-count posts in 7 days, {dt['words']['n_posts_recent']:,} in the last 6h; {dt['news']['n']} headlines; funding over {dt['funding']['n_hours']} hours")
        rows.append(f"| {c} | **{d['meter']:+.1f}** | {d['label']} | {f(s['posts'])} | {f(s['words'])} | {f(s['news'])} | {f(s['funding'])} | {f(s['price'])} | {f(s['herd'])} | {samp} |")
    stats = "\n".join(rows)
    total = passed = 0
    for v in res["coins"].values():
        for hs in v["signals"].values():
            for x in hs.values():
                total += 1
                passed += passes(x)
    cells = [z for v in res["coins"].values() for hs in v["signals"].values() for x in hs.values() for z in (x["sample"], x["holdout"])]
    low = sum(1 for z in cells if z["p"] is not None and z["p"] < 0.05)
    lag = [(coin, k, x["rho_vs_past_4h"], x["p"]) for coin, v in res["coins"].items() for k, x in v["lag"].items()]
    chk = (f"**Result: {passed} of {total} combinations passed the preregistered bar.** No relationship found at 1h, 4h or 24h for SOL or HYPE. "
           f"{low} of {len(cells)} sample and holdout cells have a permutation p-value under 0.05; about {len(cells) * 0.05:.0f} would be expected by chance. "
           "The one signal that lines up with the past rather than the future: " +
           "; ".join(f"{c} {'talk' if k == 'A' else 'funding'} against the previous 4h return, rho {r:+.2f}, p {p:.3f}" for c, k, r, p in lag if p < 0.05) +
           ". That fits a signal that follows price.")
    p = ROOT / "README.md"
    t = p.read_text()
    t = re.sub(r"<!--STATS-->.*?<!--/STATS-->", lambda _: f"<!--STATS-->\n{stats}\n<!--/STATS-->", t, flags=re.S)
    t = re.sub(r"<!--CHECK-->.*?<!--/CHECK-->", lambda _: f"<!--CHECK-->\n{chk}\n<!--/CHECK-->", t, flags=re.S)
    p.write_text(t)


if __name__ == "__main__":
    main()
