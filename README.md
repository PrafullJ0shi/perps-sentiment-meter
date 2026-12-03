<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/banner-dark.svg">
    <img alt="Perps Sentiment Meter: one needle each for SOL and HYPE from minus 100 to plus 100" src="docs/img/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="PREREGISTRATION.md"><img alt="Status: untested" src="https://img.shields.io/badge/meter-untested-A3123A"></a>
  <a href="docs/first-check.md"><img alt="First check: no link found" src="https://img.shields.io/badge/first%20check-no%20link%20found-1B1A18"></a>
  <img alt="Data: public only, read-only" src="https://img.shields.io/badge/data-public%20only%2C%20read--only-5D5A53">
  <img alt="Python 3.10 and up" src="https://img.shields.io/badge/python-3.10%2B-5D5A53">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-5D5A53"></a>
</p>

# Perps Sentiment Meter

A read-only mood meter for SOL and HYPE perpetuals. It reads what people say on X, what the headlines say, where funding and price sit, and what the verified traders in [Herd of Top Traders](https://github.com/PrafullJ0shi/herd-of-top-traders) hold. It turns that into one needle from -100 (bearish) to +100 (bullish) per coin and writes a plain market read from the same numbers.

It places no orders, posts nothing and needs no keys. **The meter is untested.** Sentiment is often a lagging signal (people talk after price moves) and, at extremes, a contrarian one. The first check on the one week of history X allows found no link between these signals and the next 1h, 4h or 24h return. Nothing here is advice.

**Live page:** https://prafullj0shi.github.io/perps-sentiment-meter/

## Readings now

<!--STATS-->
As of 2026-12-03 19:00:00 UTC. Status: untested.

| Coin | Meter | Label | Posts | Words | News | Funding | Price | Herd | Sample behind it |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| SOL | **-18.6** | mixed | -0.9 | +14.6 | -40.1 | +53.6 | -84.3 | -31.2 | 24 posts (5 spam, 23 authors); 39,531 word-count posts in 7 days, 2,559 in the last 6h; 5 headlines; funding over 192 hours |
| HYPE | **-17.6** | mixed | -6.9 | -1.9 | -53.9 | +17.7 | -38.4 | -22.0 | 25 posts (1 spam, 9 authors); 22,689 word-count posts in 7 days, 1,447 in the last 6h; 4 headlines; funding over 192 hours |
<!--/STATS-->

## What goes in

| Part | Weight | How it is scored |
| --- | ---: | --- |
| Herd of Top Traders meter | 0.30 | Copied as is from the Herd meter (-100 to +100). Public Hyperliquid positions of verified wallets. |
| X posts | 0.20 | A sample of recent posts. Each one is scored by a word list (`src/psm/lexicon.py`), weighted by `log10(10 + followers)` times engagement, spam at zero weight, one voice per author. |
| X word counts | 0.15 | Hourly counts of bullish-word and bearish-word posts. The last 6 hours' bullish share against the week, as a z-score through `tanh`. About 40,000 posts a week for SOL. |
| 24h price move | 0.15 | `tanh(return / 5%)` times 100. |
| Headlines | 0.10 | The same word list on headline text. |
| Funding rate | 0.10 | Where the current funding rate sits in its own week, as a percentile mapped to -100..+100. Positive means the crowd is long. |

The weights are written down once, in `src/psm/meter.py`. If a part has no data in a run, the others are re-scaled to add to 1. Labels: bullish at +30 and above, bearish at -30 and below, mixed between. A reading at 60 or beyond in either direction is flagged extreme.

Every post's score can be explained. `python -m psm score "Solana is not bullish, long liquidations"` prints the words that fired, their weights and any rule that changed them. [`docs/posts-scored.md`](docs/posts-scored.md) lists every post in the live sample with its score, its weight and why.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/architecture-dark.svg">
    <img alt="Five sources are cleaned, scored, combined into the meter and written as a report and a history file" src="docs/img/architecture-light.svg" width="100%">
  </picture>
</p>

## First check

Written down before it was run: [PREREGISTRATION.md](PREREGISTRATION.md). The first 96 hours are the sample, the last 46 the holdout. Only two inputs have hourly history (X word counts and funding), so only those were graded. The full meter has no history yet and `data/history.jsonl` starts collecting it with the first run.

<!--CHECK-->
**Result: 0 of 18 combinations passed the preregistered bar.** No relationship found at 1h, 4h or 24h for SOL or HYPE. 1 of 36 sample and holdout cells have a permutation p-value under 0.05; about 2 would be expected by chance. The one signal that lines up with the past rather than the future: SOL funding against the previous 4h return, rho +0.44, p 0.010; HYPE talk against the previous 4h return, rho +0.29, p 0.031. That fits a signal that follows price.
<!--/CHECK-->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/dots-dark.svg">
    <img alt="Dot chart: nearly every correlation between sentiment signals and forward returns falls inside the noise band" src="docs/img/dots-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/series-dark.svg">
    <img alt="Hourly price and X talk for SOL and HYPE over six days" src="docs/img/series-light.svg" width="100%">
  </picture>
</p>

Full tables: [docs/first-check.md](docs/first-check.md). A first market read for SOL and HYPE is in [reports/latest.md](reports/latest.md).

## Install

```bash
git clone https://github.com/PrafullJ0shi/perps-sentiment-meter
cd perps-sentiment-meter
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
```

No other dependencies. Python 3.10 or newer.

## Quickstart

This runs on the data shipped in `data/raw/`:

```bash
python -m psm run --as-of 2026-12-03T19:00:00Z   # meter, report, posts table, history line
python -m psm check                              # the preregistered first check
python -m psm score "SOL rebounds, bulls buying the dip"
pytest                                           # 15 tests
```

To refresh the Hyperliquid inputs from the public API (no key):

```bash
python -m psm fetch-hl            # candles, funding, open interest, last 8 days
python -m psm run
```

### X and headline inputs

The X posts, X counts and headlines in `data/raw/` were fetched with an X connector and a web search on 3 Dec 2026 and saved as the JSON files described in `data/raw/x_posts_live.json`, `x_counts.json` and `news_live.json`. The code does not call X itself, so there is no key to leak. To refresh them, write files in the same shape. X's recent search only reaches back 7 days and caps a page at 25 posts, so the post sample is small by design.

## What is where

| Path | What |
| --- | --- |
| `DESIGN.md` | The look: colour, type, spacing, figure rules. Written first. |
| `PREREGISTRATION.md` | How the meter will be graded, written before the first check. |
| `src/psm/` | `lexicon.py` word list, `posts.py` spam and reach, `meter.py` weights, `check.py` first check, `report.py`, `hl.py`, `history.py`, `cli.py`. |
| `data/raw/` | Everything fetched: X counts and posts, headlines, Hyperliquid candles and funding, a Herd meter snapshot. |
| `data/meter_latest.json` | The latest reading with every sub-score and its detail. |
| `data/history.jsonl` | One line per coin per run, kept so the meter can be graded later. |
| `reports/` | The written market read, one file per day and `latest.md`. |
| `docs/` | First check tables, every post scored, figures (`docs/img/`), handwritten notes (`docs/hand/`). |
| `scripts/` | `make_figures.py`, `build_site.py`, `hand_process.py`. |
| `site/` | The static page. |

## Limits

- One week of history, one sell-off. The first check cannot say much, and it says so.
- The word list is crude. "Rebounds from $62" scores bullish, "large cryptocurrencies decrease" needed a word added after the first run. A negator flips the next two words even across a comma. The list is short on purpose so you can read all of it.
- Word counts include bots and shill posts, and the counts endpoint cannot be filtered by follower count.
- The post sample is one relevancy page per coin, 24 to 25 posts. Most of them are bots, project promotion or data feeds. A handful of authors can dominate a coin's score.
- Funding on Hyperliquid sits on a floor (0.00125% an hour, 11% a year) most of the time, so its percentile is coarse.
- BTC and ETH are not included yet.

## Handwriting

The margin notes are written with [Ductus](https://github.com/PrafullJ0shi/ductus) in my own hand. Only the finished note images are in `docs/hand/`. The photos and the style profile they came from are private and are not in this repository.

## Licence

MIT. See [LICENSE](LICENSE).
