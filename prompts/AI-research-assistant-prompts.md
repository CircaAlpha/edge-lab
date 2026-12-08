# AI research assistant prompts (free replacement for QuantPad's Quant Copilot)

Use these in any free AI chat (Claude, ChatGPT, Gemini). Paste the AI's code into a
new cell in `edge_lab_free.ipynb` in Google Colab (or run it with Python on your PC).

---

## 1. Start every chat with this

```
You are my quant research assistant. I research trading ideas in Python
(pandas, numpy) in a Google Colab notebook. My data is a pandas DataFrame
called `df` with a DatetimeIndex and columns Open, High, Low, Close, Volume.
Features live in a DataFrame `f` with the same index.

Rules you must always follow:
- No look-ahead: every feature at bar i may only use data up to bar i's close.
- Trades enter at the NEXT bar's open, never the signal bar's close.
- Include costs (I'll give a round-trip cost in % of price).
- Only use the in-sample part (first 70% of bars) unless I say "open the vault".
- Count and report how many parameter variants each test tries.
- Keep code short, commented, and runnable as one Colab cell.
```

---

## 2. Project setup (course module 1)

```
Download NQ=F 1-hour bars for the last 730 days with yfinance, convert the
index to New York time, drop duplicates, and print a data-quality report:
missing bars per day, largest gaps, and the date where in-sample ends (70%).
```

## 3. Build features (module 2)

```
Add these features to `f`, past data only:
1) 20-bar linear-regression slope of Close divided by ATR(14)
2) 10-bar high-low range divided by the 100-bar average bar range
3) (Close - 20-bar mean) / 20-bar standard deviation
Plot each feature's histogram and print the rank correlation of each with the
next 12-bar forward return, in-sample only.
```

## 4. Event study (module 3)

```
Define an event: a bar whose return is below -2x the rolling 20-bar standard
deviation of returns (computed from prior bars only). Skip events within 12 bars
of the previous one. In-sample only, compare the average forward 1-, 6- and
12-bar returns at events vs. at every bar, with t-statistics and counts.
```

## 5. Context breakdown (module 4)

```
For each event, add context measured at the event bar: volatility percentile
(20-bar std vs. its last 250 values), hour of day, above/below the 50-bar mean,
and distance to the prior day's high and low in ATR units. Add outcomes:
12-bar forward return, MFE and MAE over 12 bars. Split outcomes by quintile of
each numeric context and by category for the others. Show a table, flag buckets
with fewer than 30 events, in-sample only.
```

## 6. Prop challenge Monte Carlo (module 5)

```
Using my in-sample trade P&L list (per 1 contract, in USD), simulate 10,000
challenge attempts by resampling trades: $3,000 profit target, $2,000 trailing
max loss (trailing the highest closed balance). Vary contracts from 1 to 5.
Report pass probability, median trades to pass, attempts per pass, and expected
value net of a $49 fee per attempt. Also run it with zero edge (P&L shifted so
the mean is 0) as a baseline.
```

## 7. Rules, backtest, export (module 6)

```
Turn this into a strategy: enter long at the next bar's open after my event when
volatility percentile is below 50; exit after 12 bars. Cost 0.02% round trip.
Backtest in-sample. Report trades, win rate, avg return, t-stat, max drawdown.
Show a grid of t-stats for vol filter 30/40/50/60/70 x hold 6/12/24 bars and
say how many variants that is. Export trades.csv with columns:
Date/Time, Profit USD, Return pct, Vol percentile, Hour.
```

---

## Useful extra prompts

**Check for look-ahead bias**
```
Review this code line by line for look-ahead bias, survivorship bias, and
unrealistic fills. List every problem and give the fixed code.
```

**Robustness**
```
Run these robustness checks in-sample: double the costs, remove the 5 best
trades, split results by calendar year, and a walk-forward test (fit on 12
months, trade the next 3, roll forward). Summarise in one table.
```

**Fix an error**
```
This Colab cell gives the error below. Explain the cause in one sentence and
give the corrected cell.
<paste the error>
```

---

Then bring the results back to null-edge:
- `prices.csv` → **Research lab** (Free lab section)
- `trades.csv` → **Trade lab**
- number of variants tried → **Strategy scorecard**

Educational only. Not financial advice.
