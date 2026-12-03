"""Draw every figure from the data files, in a light and a dark version.

    python scripts/make_figures.py

Editorial SVG, one accent, no shadows, right-angle connectors only, structural
geometry on a 4 px grid. Handwritten notes are the finished PNGs in docs/hand/.
"""
from __future__ import annotations

import base64
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psm import hl  # noqa: E402

PAL = {
    "light": dict(paper="#F6F2EA", paper2="#EDE7DA", ink="#1B1A18", muted="#5D5A53", rule="#D2CBBC", accent="#A3123A", tint="#A3123A14"),
    "dark": dict(paper="#141311", paper2="#1E1C19", ink="#EFEAE0", muted="#A9A398", rule="#3A3731", accent="#E2486E", tint="#E2486E1F"),
}
SERIF = "'Source Serif 4', Georgia, 'Times New Roman', serif"
SANS = "'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif"
OUT = ROOT / "docs" / "img"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;")


def hand(name: str, theme: str, x: float, y: float, w: float) -> str:
    p = ROOT / "docs" / "hand" / f"{name}-{theme}.png"
    if not p.exists():
        return ""
    from struct import unpack
    b = p.read_bytes()
    pw, ph = unpack(">II", b[16:24])
    h = w * ph / pw
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h:.1f}" '
            f'href="data:image/png;base64,{base64.b64encode(b).decode()}"/>')


def head(slug: str, title: str, desc: str, w: int, h: int, c: dict) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="{slug}-title {slug}-desc">',
        f'<title id="{slug}-title">{esc(title)}</title>',
        f'<desc id="{slug}-desc">{esc(desc)}</desc>',
        "<defs>",
        f'<marker id="{slug}-ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c["muted"]}"/></marker>',
        f'<marker id="{slug}-ara" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{c["accent"]}"/></marker>',
        "</defs>",
        f'<rect width="{w}" height="{h}" fill="{c["paper"]}"/>',
    ]


def text(x, y, s, size=13, fill="#000", family=SANS, weight=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


# ---------------------------------------------------------------- architecture
def architecture(theme: str) -> str:
    c = PAL[theme]
    slug = f"arch-{theme}"
    W, H = 1264, 472
    o = head(slug, "How the meter is built", "Five sources are cleaned, scored, combined into one meter from minus 100 to plus 100, and written out as a report and a history file.", W, H, c)
    o.append(text(32, 36, "How I did it", 24, c["ink"], SERIF, 600))
    srcs = [("X posts", "search, last hours"), ("X word counts", "bull and bear words, hourly"), ("Headlines", "web search"),
            ("Hyperliquid", "price, funding, OI"), ("Herd meter", "verified wallets, positions")]
    y0, bh, gap = 72, 48, 20
    cl_y, cl_h = y0, 5 * bh + 4 * gap
    cy = cl_y + cl_h // 2
    xs = dict(src=32, cl=296, sc=552, me=808, re=1064)
    wd = dict(src=200, cl=160, sc=160, me=160, re=168)
    # connectors first
    for i in range(5):
        yy = y0 + i * (bh + gap) + bh // 2
        o.append(f'<line x1="{xs["src"]+wd["src"]}" y1="{yy}" x2="{xs["cl"]}" y2="{yy}" stroke="{c["muted"]}" stroke-width="1.5" marker-end="url(#{slug}-ar)"/>')
    for a, b, acc in (("cl", "sc", False), ("sc", "me", True), ("me", "re", False)):
        col = c["accent"] if acc else c["muted"]
        mk = "ara" if acc else "ar"
        o.append(f'<line x1="{xs[a]+wd[a]}" y1="{cy}" x2="{xs[b]}" y2="{cy}" stroke="{col}" stroke-width="{2 if acc else 1.5}" marker-end="url(#{slug}-{mk})"/>')
    for a, lab, w in (("cl", "SPAM OUT", 80), ("sc", "SUB-SCORES", 88), ("me", "-100 TO +100", 92)):
        mx = xs[a] + wd[a] + 48
        o.append(f'<rect x="{mx-w//2}" y="{cy-28}" width="{w}" height="16" fill="{c["paper"]}"/>')
        o.append(text(mx, cy - 16, lab, 10, c["muted"], SANS, 500, "middle", 'letter-spacing="0.06em"'))
    # nodes
    for i, (n, s) in enumerate(srcs):
        yy = y0 + i * (bh + gap)
        o.append(f'<rect x="{xs["src"]}" y="{yy}" width="{wd["src"]}" height="{bh}" rx="4" fill="{c["paper"]}" stroke="{c["rule"]}" stroke-width="1.5"/>')
        o.append(text(xs["src"] + 16, yy + 21, n, 14, c["ink"], SANS, 600))
        o.append(text(xs["src"] + 16, yy + 38, s, 11, c["muted"]))
    def box(k, name, sub1, sub2, y, h, focal=False):
        o.append(f'<rect x="{xs[k]}" y="{y}" width="{wd[k]}" height="{h}" rx="4" fill="{c["tint"] if focal else c["paper"]}" stroke="{c["accent"] if focal else c["ink"]}" stroke-width="{2 if focal else 1.5}"/>')
        o.append(text(xs[k] + 16, y + 28, name, 16, c["accent"] if focal else c["ink"], SANS, 600))
        o.append(text(xs[k] + 16, y + 48, sub1, 11, c["muted"]))
        if sub2:
            o.append(text(xs[k] + 16, y + 64, sub2, 11, c["muted"]))
    box("cl", "Clean", "drop spam, pitches", "and duplicates", cl_y, cl_h)
    box("sc", "Score", "word list, z-scores,", "percentiles", cy - 40, 80)
    box("me", "Meter", "six weights, one", "number", cy - 40, 80, True)
    box("re", "Report", "markdown and", "history.jsonl", cy - 40, 80)
    # legend strip
    ly = H - 40
    o.append(f'<rect x="32" y="{ly}" width="16" height="12" rx="2" fill="{c["paper"]}" stroke="{c["rule"]}" stroke-width="1.5"/>')
    o.append(text(56, ly + 11, "source", 11, c["muted"]))
    o.append(f'<rect x="120" y="{ly}" width="16" height="12" rx="2" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    o.append(text(144, ly + 11, "step", 11, c["muted"]))
    o.append(f'<rect x="200" y="{ly}" width="16" height="12" rx="2" fill="{c["tint"]}" stroke="{c["accent"]}" stroke-width="2"/>')
    o.append(text(224, ly + 11, "the published number", 11, c["muted"]))
    o.append(hand("weights", theme, 800, 300, 300))
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- meter scale
def scale_rows(m: dict, c: dict, x0: int, x1: int, y: int, coin: str, slug: str) -> list[str]:
    d = m["coins"][coin]
    def X(v):
        return x0 + (v + 100) / 200 * (x1 - x0)
    o = [text(x0 - 16, y + 5, coin, 16, c["ink"], SANS, 600, "end")]
    o.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    for v in (-100, -30, 0, 30, 100):
        o.append(f'<line x1="{X(v)}" y1="{y-6}" x2="{X(v)}" y2="{y+6}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    # sub-score ticks, muted
    names = {"posts": "posts", "words": "words", "news": "news", "funding": "funding", "price": "price", "herd": "herd"}
    placed = []
    for k, v in d["sub_scores"].items():
        if v is None:
            continue
        o.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="4" fill="{c["paper"]}" stroke="{c["muted"]}" stroke-width="1.5"/>')
        row = 0
        while any(abs(X(v) - px) < 58 and r == row for px, r in placed):
            row += 1
        placed.append((X(v), row))
        o.append(text(X(v), y + 28 + row * 14, names[k], 11, c["muted"], SANS, 400, "middle"))
    mv = d["meter"]
    o.append(f'<line x1="{X(mv):.1f}" y1="{y-18}" x2="{X(mv):.1f}" y2="{y+10}" stroke="{c["accent"]}" stroke-width="3"/>')
    o.append(text(X(mv), y - 26, f"{mv:+.1f}", 18, c["accent"], SANS, 600, "middle"))
    return o


def meter_figure(theme: str, m: dict, banner: bool = False) -> str:
    c = PAL[theme]
    slug = f"{'banner' if banner else 'meter'}-{theme}"
    W, H = (1280, 360) if banner else (960, 392)
    o = head(slug, "Perps Sentiment Meter" if banner else "The two needles, SOL and HYPE",
             "Each coin has one reading from minus 100 to plus 100. Open circles are the parts it is made from. Labels start at plus or minus 30.", W, H, c)
    x0, x1 = (520, 1220) if banner else (112, 880)
    top = 112 if banner else 96
    if banner:
        o.append(text(40, 84, "Perps Sentiment Meter", 36, c["ink"], SERIF, 600))
        for k, ln in enumerate(["X talk, headlines, funding, price", "and what verified traders hold.", "One needle each for SOL and HYPE."]):
            o.append(text(40, 124 + k * 24, ln, 16, c["muted"], SERIF))
    else:
        o.append(text(40, 44, "Meter, as of " + m["as_of_utc"].replace("T", " ").replace("Z", " UTC"), 13, c["muted"], SANS, 500))
    ys = {"SOL": top + 40, "HYPE": top + 168}
    for coin, y in ys.items():
        o += scale_rows(m, c, x0, x1, y, coin, slug)
    ya = ys["HYPE"] + 76
    for v, lab in ((-100, "-100 bearish"), (-30, "-30"), (0, "0"), (30, "+30"), (100, "+100 bullish")):
        xx = x0 + (v + 100) / 200 * (x1 - x0)
        o.append(text(xx, ya, lab, 11, c["muted"], SANS, 400, "middle" if v not in (-100, 100) else ("start" if v == -100 else "end")))
    o.append(text(x0, ya + 24, "Open circles: posts, words, news, funding, price, herd. Bar: the weighted meter. Untested.", 11, c["muted"]))
    if banner:
        o.append(hand("untested", theme, 40, 220, 230))
    else:
        o.append(hand("parts", theme, 640, 8, 230))
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- series
def series_figure(theme: str) -> str:
    from psm import check
    c = PAL[theme]
    slug = f"series-{theme}"
    W, H = 960, 576
    o = head(slug, "Price and X talk, hour by hour", "Two small panels per coin: the hourly close, and the bullish share of X posts as a z-score. Both for 27 November to 3 December 2026.", W, H, c)
    o.append(text(40, 36, "Price and X talk, hour by hour", 24, c["ink"], SERIF, 600))
    px0, px1 = 120, 920
    for r, coin in enumerate(("SOL", "HYPE")):
        s = check.build_series(coin, str(ROOT / "data/raw"))
        n = len(s["close"])
        top = 80 + r * 232
        cl = [v for v in s["close"] if v]
        lo, hi = min(cl), max(cl)
        def X(i):
            return px0 + i / (n - 1) * (px1 - px0)
        # price panel
        ph = 80
        def Yp(v):
            return top + ph - (v - lo) / (hi - lo) * ph
        pts = " ".join(f"{X(i):.1f},{Yp(v):.1f}" for i, v in enumerate(s["close"]) if v)
        o.append(f'<line x1="{px0}" y1="{top+ph}" x2="{px1}" y2="{top+ph}" stroke="{c["rule"]}" stroke-width="1"/>')
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c["ink"]}" stroke-width="1.5"/>')
        o.append(text(px0 - 12, top + 12, f"{hi:.1f}", 11, c["muted"], SANS, 400, "end"))
        o.append(text(px0 - 12, top + ph, f"{lo:.1f}", 11, c["muted"], SANS, 400, "end"))
        o.append(text(px0, top - 8, coin + " price (hourly close)", 13, c["ink"], SANS, 600))
        # talk panel
        t2 = top + ph + 24
        zh = 64
        zs = s["z"]
        zmax = max(2.5, max(abs(v) for v in zs))
        def Yz(v):
            return t2 + zh / 2 - v / zmax * zh / 2
        zp = " ".join(f"{X(i):.1f},{Yz(v):.1f}" for i, v in enumerate(zs))
        o.append(f'<line x1="{px0}" y1="{Yz(0):.1f}" x2="{px1}" y2="{Yz(0):.1f}" stroke="{c["rule"]}" stroke-width="1"/>')
        o.append(f'<polyline points="{zp}" fill="none" stroke="{c["accent"]}" stroke-width="1.5"/>')
        o.append(text(px0 - 12, Yz(0) + 4, "0", 11, c["muted"], SANS, 400, "end"))
        o.append(text(px0, t2 - 8, coin + " talk (bullish share of X posts, z-score)", 13, c["accent"], SANS, 600))
        if r == 1:
            for d, lab, an in ((0, "27 Nov 19:00", "start"), (72, "30 Nov 19:00", "middle"), (142, "3 Dec 17:00", "end")):
                o.append(text(X(d), t2 + zh + 20, lab + " UTC", 11, c["muted"], SANS, 400, an))
    o.append(text(40, H - 16, "Source: Hyperliquid 1h candles; X recent counts. 143 whole hours. A smoothed 3 hours.", 11, c["muted"]))
    o.append(hand("small", theme, 640, H - 58, 260))
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- dots
def dots_figure(theme: str) -> str:
    c = PAL[theme]
    res = json.load(open(ROOT / "data/first_check.json"))
    slug = f"dots-{theme}"
    W, H = 960, 592
    o = head(slug, "First check: correlation with forward returns", "Spearman correlation of three sentiment signals with the next 1, 4 and 24 hour return, in the sample and the holdout, for SOL and HYPE. Nearly all points sit inside the band expected from noise.", W, H, c)
    o.append(text(40, 36, "First check: does the signal predict the next return?", 24, c["ink"], SERIF, 600))
    names = {"A": "talk", "B": "funding", "C": "blend"}
    for pi, coin in enumerate(("SOL", "HYPE")):
        x0, x1 = 120 + pi * 440, 120 + pi * 440 + 340
        def X(v):
            return x0 + (v + 0.6) / 1.2 * (x1 - x0)
        top = 92
        o.append(text((x0 + x1) / 2, top - 16, coin, 16, c["ink"], SANS, 600, "middle"))
        band = 0.2
        o.append(f'<rect x="{X(-band):.1f}" y="{top-4}" width="{X(band)-X(-band):.1f}" height="{9*40+8}" fill="{c["paper2"]}"/>')
        o.append(f'<line x1="{X(0):.1f}" y1="{top-4}" x2="{X(0):.1f}" y2="{top+9*40+4}" stroke="{c["muted"]}" stroke-width="1"/>')
        row = 0
        for key in "ABC":
            for h in ("1h", "4h", "24h"):
                yy = top + row * 40 + 20
                if pi == 0:
                    o.append(text(40, yy + 4, f"{names[key]} {h}", 12, c["ink"], SANS, 500))
                x = res["coins"][coin]["signals"][key][h]
                for part, filled in (("sample", False), ("holdout", True)):
                    z = x[part]
                    if z["rho"] is None:
                        continue
                    focal = z["p"] is not None and z["p"] < 0.05
                    col = c["accent"] if focal else c["ink"]
                    fill = col if filled else c["paper"]
                    cy_ = yy - 5 if not filled else yy + 5
                    o.append(f'<circle cx="{X(z["rho"]):.1f}" cy="{cy_}" r="4" fill="{fill}" stroke="{col}" stroke-width="1.5"/>')
                row += 1
        for v in (-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6):
            o.append(text(X(v), top + 9 * 40 + 28, f"{v:+.1f}".replace("+0.0", "0").replace("-0.0", "0"), 11, c["muted"], SANS, 400, "middle"))
    yl = H - 52
    o.append(f'<circle cx="48" cy="{yl}" r="4" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    o.append(text(60, yl + 4, "sample, first 96 hours", 11, c["muted"]))
    o.append(f'<circle cx="220" cy="{yl}" r="4" fill="{c["ink"]}" stroke="{c["ink"]}" stroke-width="1.5"/>')
    o.append(text(232, yl + 4, "holdout, the rest", 11, c["muted"]))
    o.append(f'<circle cx="372" cy="{yl}" r="4" fill="{c["accent"]}" stroke="{c["accent"]}" stroke-width="1.5"/>')
    o.append(text(384, yl + 4, "permutation p under 0.05", 11, c["muted"]))
    o.append(f'<rect x="560" y="{yl-6}" width="24" height="12" fill="{c["paper2"]}"/>')
    o.append(text(592, yl + 4, "about 95% of noise (plus or minus 0.2 at n of 96)", 11, c["muted"]))
    o.append(text(40, H - 20, "24 hour holdout has 23 hours only, so its points are the least reliable. Source: data/first_check.json.", 11, c["muted"]))
    o.append(hand("nolink", theme, 640, 20, 200))
    o.append("</svg>")
    return "\n".join(o)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m = json.load(open(ROOT / "data/meter_latest.json"))
    for theme in ("light", "dark"):
        (OUT / f"architecture-{theme}.svg").write_text(architecture(theme))
        (OUT / f"meter-{theme}.svg").write_text(meter_figure(theme, m))
        (OUT / f"banner-{theme}.svg").write_text(meter_figure(theme, m, banner=True))
        (OUT / f"series-{theme}.svg").write_text(series_figure(theme))
        (OUT / f"dots-{theme}.svg").write_text(dots_figure(theme))
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
