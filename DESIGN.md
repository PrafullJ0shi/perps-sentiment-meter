# Design

Perps Sentiment Meter shows one number per coin, from -100 (bearish) to +100 (bullish), and the written market read behind it. This file is the look. It was written before any page or chart, and every figure in the repo follows it.

## Direction

A research report, not a dashboard. Think Tufte's small multiples and a NASA technical memo: a plain sheet, a narrow column of serif text, thin rules, numbers in a mono face, and almost no ornament. The reader should be able to tell in ten seconds what the needle says, and in two minutes how it was made and how much to trust it (so far: not much, it is untested).

Rules the whole repo keeps:

1. One accent colour. Everything else is ink, grey or paper.
2. Two typefaces only.
3. A fixed type scale and a fixed spacing scale (below). No other sizes.
4. No shadows, glows, gradients, emoji, rounded cards or taglines.
5. Every number on a page comes from a file in `data/`. Nothing is typed in by hand.
6. A chart carries its own caption and its own sample size. If a result is "no relationship found", the caption says so.
7. Handwritten margin notes are the only decoration. They are rendered with Ductus in my own hand and say something a reader needs (a warning, a caveat, a pointer). They are images, never fonts.

## Colour

| Token | Light | Dark | Job |
| --- | --- | --- | --- |
| `paper` | `#F6F2EA` | `#141311` | Page ground |
| `paper-2` | `#EDE7DA` | `#1E1C19` | Table header band, chart plot area |
| `ink` | `#1B1A18` | `#EFEAE0` | Text, data lines |
| `muted` | `#5D5A53` | `#A9A398` | Secondary text, axes |
| `rule` | `#D2CBBC` | `#3A3731` | Hairlines |
| `accent` | `#A3123A` | `#E2486E` | The one focal element in a figure: the needle, the headline bar, the key arrow |

The accent is also the Herd of Top Traders accent, so the two repos read as one family. Bearish and bullish are told apart by sign, position and words, never by a second colour, so every figure reads in greyscale.

## Type

| Role | Family | Weight | Size |
| --- | --- | --- | --- |
| Title | Source Serif 4 | 600 | 40 px |
| Section | Source Serif 4 | 600 | 24 px |
| Body | Source Serif 4 | 400 | 17 px, line height 1.55 |
| Caption, table, axis | IBM Plex Sans (tabular figures) | 400/500 | 13 px |
| Small label | IBM Plex Sans | 500 | 11 px, letter spacing .06em, upper case |

Both families are SIL Open Font License and are vendored in `site/fonts/`. Inter, Roboto and Space Grotesk are not used.

## Spacing

An 8 px base. Allowed steps: 4, 8, 16, 24, 40, 64. Column measure 680 px for text, 960 px for the chart row. Hairlines are 1 px.

## Figures

- Charts and diagrams are editorial SVG, drawn by `scripts/make_figures.py` from the data files, in a light and a dark version. They follow the diagram-design rules: accent on one or two elements, no shadows, at most nine nodes, right-angle connectors only, a mask behind every connector label, and a 4 px structural grid.
- Axes are thin, labelled directly, with no gridlines heavier than a hairline.
- The meter itself is a horizontal scale, not a speedometer: a rule from -100 to +100 with ticks at -30, 0 and +30 (the label thresholds) and one accent marker. A dial would need more ink for the same fact.
- Every figure has a handwritten note in the margin when there is one thing the reader should not miss. At most one per figure.

## Page (static site)

One column. Order: the two needles (SOL, HYPE) with the date and sample sizes; the written report; how each part of the score is made, with weights; the first check against price and what it found; how it was built; caveats. The page reads `data/meter_latest.json` and `reports/latest.md` in the browser. Dark mode follows the system setting.

## Wording

Plain sentences. No em dashes. No claims of an edge: the meter is labelled untested until the preregistered check says otherwise, and nothing here is advice.
