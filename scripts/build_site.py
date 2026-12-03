"""Copy data, figures and fonts into site/ and turn the Markdown reports into HTML.

    python scripts/build_site.py
"""
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def md_to_html(md: str, h1_as_h2: bool = True) -> str:
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[ :\-|]+\|$", lines[i + 1]):
            head = [c.strip() for c in ln.strip("|").split("|")]
            align = [("n" if c.strip().endswith(":") else "") for c in lines[i + 1].strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(f'<th class="{a}">{inline(c)}</th>' for c, a in zip(head, align)) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                out.append("<tr>" + "".join(f'<td class="{a}">{inline(c)}</td>' for c, a in zip(cells, align)) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#"))
            n = max(n + (1 if h1_as_h2 else 0), 2) if h1_as_h2 else n
            out.append(f"<h{min(n, 4)}>{inline(ln.lstrip('# ').strip())}</h{min(n, 4)}>")
        elif ln.startswith("- "):
            out.append("<ul>")
            while i < len(lines) and lines[i].startswith("- "):
                out.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            out.append("</ul>")
            continue
        elif ln.strip():
            out.append(f"<p>{inline(ln)}</p>")
        i += 1
    return "\n".join(out)


def main() -> None:
    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "reports").mkdir(exist_ok=True)
    (SITE / "img").mkdir(exist_ok=True)
    for f in ("meter_latest.json", "first_check.json"):
        shutil.copy(ROOT / "data" / f, SITE / "data" / f)
    for f in (ROOT / "docs" / "img").glob("*.svg"):
        shutil.copy(f, SITE / "img" / f.name)
    (SITE / "reports" / "latest.html").write_text(md_to_html((ROOT / "reports" / "latest.md").read_text()))
    page = md_to_html((ROOT / "docs" / "first-check.md").read_text(), h1_as_h2=False)
    (SITE / "first-check.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>First check</title><link rel="stylesheet" href="style.css"></head><body><main style="max-width:960px">'
        '<p class="small"><a href="./">Back to the meter</a></p>' + page + "</main></body></html>")
    print("site built")


if __name__ == "__main__":
    main()
