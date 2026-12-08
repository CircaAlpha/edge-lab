# null-edge

A free, do-it-yourself quant research kit: learn how prop and quant traders find an edge,
see through influencer hype, and research your own strategies with free data.

Built around DeltaTrend Trading's **The Quant Process** series, with a free replacement
for the paid QuantPad workflow.

> Educational only. Not financial advice.

---

## Quick start (Windows)

1. **Get the files:** click the green **Code** button on GitHub → **Download ZIP**, unzip it
   (e.g. to `Documents\null-edge`). Or, with git: `git clone https://github.com/CircaAlpha/null-edge.git`
2. **Double-click `START.bat`.** The first time, it:
   - installs Python 3.12 if you don't have it (then asks you to run `START.bat` again)
   - creates a private environment in `.venv` and installs the libraries
   - opens the null-edge site in your browser
   - opens the research notebook in Jupyter
3. Next time, just double-click `START.bat` again. It skips the setup.

| File | What it does |
|---|---|
| `START.bat` | Setup (first time) + opens the site and the notebook |
| `RUN_RESEARCH.bat` | Runs the research script in one go and opens the results |
| `OPEN_SITE.bat` | Opens the null-edge site only |
| `index.html` | The null-edge site (works offline; double-click to open) |
| `edge_lab_free.ipynb` | Research notebook (Jupyter or Google Colab) |
| `edge_lab_free.py` | The same research as a plain Python script |
| `prompts/AI-research-assistant-prompts.md` | Prompts for using a free AI chat as your research assistant |
| `output/` | Where `prices.csv`, `trades.csv` and `equity.png` are saved |

No install at all? Upload `edge_lab_free.ipynb` to [Google Colab](https://colab.research.google.com)
and choose **Runtime → Run all**.

---

## Where to start

Follow this order. Each step takes 20–60 minutes.

1. **Open the site** (`OPEN_SITE.bat`) and play with the experiment at the top:
   the best of hundreds of random strategies, tested on pure noise.
2. **Course → modules 0 and 1:** why public strategies stop working; how real research is done.
3. **Learn → lessons 1–7:** prop firms, edges, alpha decay, backtest traps, risk.
4. **Course → modules 2–4** with the **Feature lab:** features, events, context.
5. **First hands-on run:** in `edge_lab_free.py` (or the notebook's SETTINGS cell) keep
   `DATA_SOURCE = "synthetic"` once to see how it works, then switch to `"yfinance"`.
   Run `RUN_RESEARCH.bat`.
6. **Bring results into the site:** `output\prices.csv` → **Research lab**,
   `output\trades.csv` → **Trade lab**, variants tried → **Strategy scorecard**.
7. **Playbook phases 0–8:** the full process, with checklists.
8. **Hype vs reality** and the **Quiz** to test yourself.

## The research loop

```
Idea (hypothesis) ──► features ──► events ──► context ──► backtest (in-sample)
       ▲                                                      │
       │                                         robustness + scorecard
       │                                                      │
   log & next idea ◄── fails ── out-of-sample vault (once) ◄──┘
                                       │ passes
                                       ▼
                         paper trade ──► small live
```

## Settings you'll change most (top of `edge_lab_free.py` / notebook)

| Setting | Examples |
|---|---|
| `DATA_SOURCE` | `"yfinance"` (free), `"csv"`, `"databento"` ($125 free credits), `"synthetic"` |
| `TICKER` | `NQ=F`, `ES=F`, `SPY`, `QQQ`, `EURUSD=X`, `BTC-USD` |
| `INTERVAL` / `PERIOD` | `"1h"`/`"730d"`, `"1d"`/`"max"`, `"5m"`/`"60d"` |
| `EVENT` | `drop`, `rise`, `bo`, `bd`, `vx` |
| `CONTEXT` | `vol`, `trend`, `z`, `comp`, `hour`, `wday` |
| `OPEN_VAULT` | Set `True` **once**, when you're done tweaking |

Free data limits: Yahoo gives decades of daily bars, ~2 years of 1-hour bars and ~60 days of
5-minute bars. For longer intraday futures history use Databento's free credits.

## Using a free AI as your research assistant

Open `prompts/AI-research-assistant-prompts.md`, paste prompt 1 into Claude, ChatGPT or Gemini,
then the prompt for the module you're on. Paste the code it writes into a new notebook cell.

## Credits and sources

- DeltaTrend Trading: [Build Your Own Trading Strategy](https://www.youtube.com/watch?v=fIEwVmJJ06s),
  [The Quant Process 01](https://www.youtube.com/watch?v=M3-0LfZMsz4),
  [02](https://www.youtube.com/watch?v=TEVRiSNxs50), [03](https://www.youtube.com/watch?v=Zu4sL5u-WyU)
- McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return Predictability?*
- Chague, De-Losso & Giovannetti, *Day Trading for a Living?*
- Course summaries paraphrase the episodes' public descriptions; watch the videos for the full walkthroughs.
