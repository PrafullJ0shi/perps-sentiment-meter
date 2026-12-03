# Preregistration: does X sentiment say anything about forward returns?

Written 4 Dec 2026, before the first check was run. Nothing below was changed after seeing a result. If the method changes, the change goes in a new section at the bottom with the date, and the old text stays.

## What was already collected

The raw data was fetched first (hourly X post counts for 27 Nov 19:00 UTC to 3 Dec 18:59 UTC, Hyperliquid hourly candles and funding, a first page of live posts and a few headlines). No statistic had been computed on it when this file was written. The counts series is the only history X's recent-search window allows (7 days), so this is all there is to test.

## Question

Is the sentiment signal related to what the coin's price does next? Two coins: SOL and HYPE (Hyperliquid perpetuals, price from the 1h candle close).

## Signals tested

Only signals that can be rebuilt for every past hour:

- **A, talk.** Hourly share of bullish-word posts among bullish-word and bearish-word posts, `bull / (bull + bear)`, smoothed over 3 hours, then turned into a z-score against the whole 144-hour window. The word lists are the ones in the X count queries (see `data/raw/x_counts.json`).
- **B, positioning.** Hyperliquid hourly funding rate, turned into its percentile within the whole window, scaled to -100..+100.
- **C, blend.** The mean of A (scaled to -100..+100 by `100 * tanh(z / 2)`) and B.

The other meter inputs (reach-weighted post scores, headlines, herd positioning, price trend) have no usable hourly history, so they are **not graded here**. The full live meter is therefore untested, and the README says so.

## Outcomes

Forward log return of the 1h candle close at +1h, +4h and +24h after the signal hour. For the "talk lags price" check only: the log return over the 4 hours before the signal hour.

## Method

1. Align signals and returns by hour. Drop hours with no forward return.
2. Split by time: the first 96 aligned hours are the **sample**, the last 48 are the **holdout**. No threshold or sign is tuned on the sample, so the split only shows whether the sample result survives. For the +24h horizon the holdout has at most 24 usable hours.
3. For each coin, signal and horizon report: n, Spearman rank correlation, a p-value from a circular-shift permutation test (2,000 shifts of the signal against the returns, which keeps the autocorrelation of both series), and the share of hours where the sign of the signal matches the sign of the forward return (hours with a zero signal skipped).
4. Costs: a trading rule is tested too. Go long when the signal is above +50 on the -100..+100 scale, short when below -50, flat otherwise, hold for the horizon. Round-trip cost 0.11% (0.045% taker fee each side on Hyperliquid at the base tier, plus 0.01% allowed for slippage). Report mean return per active signal hour before and after cost, with n. Hours overlap, so these are descriptive, not independent trades.
5. Report **everything**, including cases with the wrong sign, and say "no relationship found" when the permutation p-value is above 0.05 in the sample and the holdout does not agree.

## What counts as a result

A signal counts as "worth testing live" only if, for the same coin and horizon, the sample and holdout correlations have the same sign, both permutation p-values are below 0.05, and the after-cost mean return of the rule is positive in both parts. With 6 days of data and two coins this is a high bar on purpose. Failing it means "not shown", not "proven useless".

## Known limits (stated before the run)

- 6 days is one market regime: a sharp sell-off on 3 Dec. Any link could be that one event.
- Hourly returns overlap and are autocorrelated. The permutation test handles part of that, not all.
- Word counts are a crude proxy: "short" and "long" can mean a position, a time or a length, and no spam filter can be applied to counts. Bot and shill posts are in these numbers.
- Sentiment is often a lagging signal (people talk after price moves) and, at extremes, a contrarian one. Both can look like "no relationship" in a short sample.
- Multiple comparisons: 2 coins x 3 signals x 3 horizons x 2 parts. A single p-value below 0.05 among them is expected by chance.
- Nothing here is trading advice and no profit is claimed.

## Forward grading of the live meter

From now on `psm run` appends each reading to `data/history.jsonl`. After at least 30 days of readings, `psm grade` repeats steps 1 to 5 on the full meter with the same rules and a fresh holdout of the last 30%. Until then the live meter is labelled **untested**.

## Clarifications added 4 Dec 2026 (after the first run, earlier text unchanged)

- "Past 4h return" in the lag check means the return over the 4 hours ending at the signal hour. The signal is not allowed to see anything after that hour.
- The talk z-score uses the mean and spread of the whole 143 hour window, so it has a small look-ahead. That makes the result slightly generous to signal A, not harsher. It is a known flaw, fixed in a later version by using a rolling window.
