<!-- Written by scripts/build.py from the Ledger's public data. Edit the script, not this file. -->

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="img/game-narrow-dark.svg"><source media="(max-width: 600px)" srcset="img/game-narrow-light.svg"><source media="(prefers-color-scheme: dark)" srcset="img/game-dark.svg"><img src="img/game-light.svg" width="100%" alt="A T-Rex wearing a tie jumps over red candles, each one a call that went against me. High score +35.5, average +3.8."></picture>

Pressing space won't help, it's an image. **[Play the real one](https://debjitmukherjee.com/Trex-Game/)**, my T-Rex game from February 2021 and the oldest thing on this GitHub.

I'm Debjit. These days I value companies instead of dodging cacti. Each red candle up there is a call that has gone against me. `HI` is my best call and the number beside it is my average, both in points against the index.

I'm studying for a B.Com in Kolkata and for CFA Level I. My US ratings go up in public with the Excel model attached, and a script marks them every day whether I like it or not.

[Website](https://debjitmukherjee.com) · [Research](https://debjitmukherjee.com/research) · [M&A deals](https://debjitmukherjee.com/deals) · [LinkedIn](https://www.linkedin.com/in/debjit-mukherjee101/) · [Email](mailto:debjit.mukherjee.office@gmail.com)

## Known issues

- `bug` Said Hold on Tesla in July. It went up 26%. Patched to Reduce on 23 December.
- `bug` Said Hold on Visa in July. It went up 24%. Patched to Reduce on 23 December.
- `bug` Said Hold on Alphabet in August. It went down 19%. Patched to Buy on 24 December.
- `bug` Said Buy on Alphabet in June. It returned +1.7% and the S&P 500 did +3.0%. Patched to Hold on 5 August.

## Test results

**11 of 19 passing**, coverage 13 US companies. A Buy passes by beating the index and a Reduce by trailing it. Closed calls average +10.9 points and open ones −0.3. Holds don't count, which is convenient given the list above.

<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="img/calls-narrow-dark.svg"><source media="(max-width: 600px)" srcset="img/calls-narrow-light.svg"><source media="(prefers-color-scheme: dark)" srcset="img/calls-dark.svg"><img src="img/calls-light.svg" width="100%" alt="One line for each US call with at least 15 trading days: the share price from the day it was published until the rating changed."></picture>

<details>
<summary>What I think right now</summary>
<br>

| Company | Rating | Fair value | Price at call | Published |
|:--|:--|--:|--:|--:|
| [Alphabet](https://debjitmukherjee.com/calls/GOOGL) | Buy | $333 | $292.91 | 24 Dec 2026 |
| [Amazon](https://debjitmukherjee.com/calls/AMZN) | Hold | $279 | $274.30 | 24 Dec 2026 |
| [ExxonMobil](https://debjitmukherjee.com/calls/XOM) | Reduce | $151 | $159.18 | 23 Dec 2026 |
| [Visa](https://debjitmukherjee.com/calls/V) | Reduce | $434 | $440.76 | 23 Dec 2026 |
| [Tesla](https://debjitmukherjee.com/calls/TSLA) | Reduce | $296 | $394.02 | 23 Dec 2026 |
| [Microsoft](https://debjitmukherjee.com/calls/MSFT) | Buy | $539 | $460.21 | 23 Dec 2026 |
| [Coca-Cola](https://debjitmukherjee.com/calls/KO) | Reduce | $91 | $93.59 | 23 Dec 2026 |
| [JPMorgan Chase](https://debjitmukherjee.com/calls/JPM) | Accumulate | $329 | $308.99 | 23 Dec 2026 |
| [Apple](https://debjitmukherjee.com/calls/AAPL) | Reduce | $316 | $342.43 | 23 Dec 2026 |
| [NVIDIA](https://debjitmukherjee.com/calls/NVDA) | Buy | $197 | $134.93 | 22 Dec 2026 |
| [Costco](https://debjitmukherjee.com/calls/COST) | Reduce | $1,009 | $1,047.70 | 22 Dec 2026 |
| [Caterpillar](https://debjitmukherjee.com/calls/CAT) | Reduce | $479 | $581.44 | 21 Dec 2026 |
| [Eli Lilly](https://debjitmukherjee.com/calls/LLY) | Reduce | $854 | $1,417.54 | 30 Oct 2026 |

</details>

## Things I built

- [`ledger`](https://debjitmukherjee.com/ledger/) marks every US call I make against the index, daily, including the bad ones
- [`covenant`](https://debjitmukherjee.com/covenant/) lets you pile debt on a company until something breaks
- [`redline`](https://debjitmukherjee.com/redline/) diffs two filings, because a 10-K should have a `git diff`
- [`tenline`](https://debjitmukherjee.com/tenline/) shows ten years of any S&P 500 company, straight from its SEC filings
- [`tenor`](https://debjitmukherjee.com/tenor/) puts the US Treasury curve, its inversions and credit spreads on one page
- [`meridian`](https://debjitmukherjee.com/meridian/) adjusts fair value for the mood of the market, in four countries
- [`marketpulse`](https://debjitmukherjee.com/marketpulse/) runs a Monte Carlo on world indices in your browser
- [`abacus`](https://debjitmukherjee.com/abacus/) does DCFs, comps, options and bond maths without opening Excel
- [`ikaris`](https://debjitmukherjee.com/ikaris/) sells perfume that doesn't exist, for a marketing assignment

## git log --reverse

```text
2021-02-08  add T-Rex
2021-05-27  add Geologist, a hammer and some rocks
2025        finish school, start B.Com
2026-06-15  first public call: Buy Visa at $324.62
2026-07-12  add portfolio website
2026-09-04  open a perfume shop with no perfume
2026-12-03  T-Rex can duck now, only took nearly six years
```

<sub>AFK: football and Tae Kwon Do. This page rebuilds itself daily from the [Ledger](https://debjitmukherjee.com/ledger/), last data 02 Jan 2027 12:30 UTC. My research is AI-powered, and every call is mine. Not investment advice.</sub>
