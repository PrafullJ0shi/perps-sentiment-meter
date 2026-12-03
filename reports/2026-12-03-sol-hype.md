# Market read, SOL and HYPE, as of 2026-12-03T19:00:00Z

Read-only. Public data only. Not advice. The meter is **untested** (see `PREREGISTRATION.md` and `docs/first-check.md`).

Sentiment is often a lagging signal: people talk after price moves. At extremes it can be a contrarian one. The first check on a week of data found no forward link, so treat the needle as a description of the mood, not a forecast.

## In one paragraph

SOL reads -18.6 (mixed). The biggest pull down is 24h price move (-84.3), the biggest pull up is funding rate position (+53.6). The bullish share of X talk is close to its weekly average (z +0.30). HYPE reads -17.6 (mixed). The biggest pull down is herd of top traders meter (-22.0), the biggest pull up is funding rate position (+17.7). The bullish share of X talk is close to its weekly average (z -0.04).

## SOL: meter -18.6, mixed

The meter is mixed (labels start at plus or minus 30). Mark price 67.205, -6.16% over 24 hours. Open interest about $298M, funding 0.00125% per hour (+11.0% a year, longs pay when positive).

| Part | Score | Weight used | What it is made from |
| --- | ---: | ---: | --- |
| Reach-weighted X posts | -0.9 | 0.20 | 24 posts from 23 authors, 5 given zero weight as spam, 13 with no scored word |
| X word counts (bull vs bear words) | +14.6 | 0.15 | bullish-word share 0.585 over the last 6h vs 0.564 for the week (z +0.30), 2,559 posts in the last 6h |
| Headlines | -40.1 | 0.10 | 5 headlines |
| Funding rate position | +53.6 | 0.10 | funding at the 77th percentile of 192 hours |
| 24h price move | -84.3 | 0.15 | close 67.692 |
| Herd of Top Traders meter | -31.2 | 0.30 | Herd label SELL, 14 inputs |

### What people are saying

- @MoleCrypto_ (676 followers, 0 likes), score +92.2 from adoption (+1), bullish (+3): "While others debate narratives, $Solana just keeps building and scaling. Sub-second transactions. Thriving DeFi + memes + consumer apps. Dev..." [post](https://x.com/MoleCrypto_/status/2128558125447811569)
- @ProjectionsLab (558 followers, 1 likes), score -38.0 from down (-1): "Price move, Solana. Solana is down 11.4% in 24 hours, at $63.89. On Kalshi, Solana at $63.50 or above at the 9:00 AM ET close costs 52.7 cen..." [post](https://x.com/ProjectionsLab/status/2128476127639248921)
- @MarketCapOf (13,178 followers, 0 likes), score -19.7 from threat (-1.5), upgrade (+1): "Solana is racing to secure its network against a threat that could reshape blockchain security, with developers targeting March 2027 for a q..." [post](https://x.com/MarketCapOf/status/2128475275621183692)

Texts are in `data/raw/x_posts_live.json` and every post's score is in `docs/posts-scored.md`.

### Headlines

- Solana rebounds from $62 as $75 looms over recovery, score +83.4. [https://crypto.news/solana-price-rebounds-62-75-resistance/](https://crypto.news/solana-price-rebounds-62-75-resistance/)
- Solana Slides to $67.52 as Long Liquidations Reach $11.29 Million, score -76.2. [https://econotimes.com/Solana-Slides-to-67-52-as-Long-Liquidations-Reach-11-29-Million-1782868](https://econotimes.com/Solana-Slides-to-67-52-as-Long-Liquidations-Reach-11-29-Million-1782868)
- Why Solana Crashed 13% Today: Sell-Off, Liquidations and the NSA's Quantum Warning, score -99.5. [https://www.cryptotimes.io/2026/12/03/why-solana-crashed-13-today-sell-off-liquidations-and-the-nsas-quantum-warning/](https://www.cryptotimes.io/2026/12/03/why-solana-crashed-13-today-sell-off-liquidations-and-the-nsas-quantum-warning/)
- SOL Slides Amid Quantum Fears, score -88.5. [https://coinmarketcap.com/cmc-ai/solana/latest-updates/](https://coinmarketcap.com/cmc-ai/solana/latest-updates/)
- Bitcoin leads way as large cryptocurrencies decrease, score -19.7. [https://www.marketwatch.com/data-news/bitcoin-leads-way-as-large-cryptocurrencies-decrease-cd4606e8-86b0771f9243](https://www.marketwatch.com/data-news/bitcoin-leads-way-as-large-cryptocurrencies-decrease-cd4606e8-86b0771f9243)

## HYPE: meter -17.6, mixed

The meter is mixed (labels start at plus or minus 30). Mark price 64.883, -2.02% over 24 hours. Open interest about $1,187M, funding 0.00125% per hour (+11.0% a year, longs pay when positive).

| Part | Score | Weight used | What it is made from |
| --- | ---: | ---: | --- |
| Reach-weighted X posts | -6.9 | 0.20 | 25 posts from 9 authors, 1 given zero weight as spam, 8 with no scored word |
| X word counts (bull vs bear words) | -1.9 | 0.15 | bullish-word share 0.578 over the last 6h vs 0.580 for the week (z -0.04), 1,447 posts in the last 6h |
| Headlines | -53.9 | 0.10 | 4 headlines |
| Funding rate position | +17.7 | 0.10 | funding at the 59th percentile of 192 hours |
| 24h price move | -38.4 | 0.15 | close 64.976 |
| Herd of Top Traders meter | -22.0 | 0.30 | Herd label NEUTRAL, 13 inputs |

### What people are saying

- @heliosliq (1,327 followers, 15 likes), score -53.7 from drops (-1.5): "Introducing Hedged LP on Helios. LPs earn fees, but the position's dollar value still rides HYPE. When HYPE drops 8%, so does your position...." [post](https://x.com/heliosliq/status/2128495295482745329)
- @analyticsinme (12,532 followers, 0 likes), score +76.2 from etf (+0.5), gains (+1), institutional (+0.5), etf (+0.5): "Hyperliquid's HYPE Joins Franklin Templeton Crypto Index ETF. Hyperliquid gains further institutional exposure as Franklin Templeton adds HY..." [post](https://x.com/analyticsinme/status/2128500757762842830)
- @autoliquidtrade (122 followers, 0 likes), score -76.2 from down (-1), falling (-1.5): "1.6% down in 24h for HYPE on Hyperliquid. a HYPE/BTC high can coexist with a falling HYPE price, @jamesonxbt." [post](https://x.com/autoliquidtrade/status/2128535085976891813)

Texts are in `data/raw/x_posts_live.json` and every post's score is in `docs/posts-scored.md`.

### Headlines

- Hyperliquid Falls 4.3% in One Hour to $57.41; $2.54M Liquidated, score -88.5. [https://www.tokenpost.com/news/investing/67655](https://www.tokenpost.com/news/investing/67655)
- What Moved Hyperliquid Today: Liquidations, OI, score -53.7. [https://blockmetric.io/hyperliquid-today](https://blockmetric.io/hyperliquid-today)
- Why is HYPE's price down today? HYPE has fallen much less than the broader market, score -19.7. [https://coinmarketcap.com/cmc-ai/hyperliquid/price-analysis/](https://coinmarketcap.com/cmc-ai/hyperliquid/price-analysis/)
- Hyperliquid Hosts Massive Liquidation, score -53.7. [https://coinmarketcap.com/cmc-ai/hyperliquid/latest-updates/](https://coinmarketcap.com/cmc-ai/hyperliquid/latest-updates/)
