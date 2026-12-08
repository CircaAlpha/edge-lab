# %% [markdown]
# # null-edge: free quant research notebook
# A free, do-it-yourself version of the QuantPad workflow from DeltaTrend Trading's
# "The Quant Process" series: data -> features -> events -> context -> backtest ->
# one-time out-of-sample test -> export.
#
# **How to use (Google Colab):** set the SETTINGS cell, then Runtime -> Run all.
# At the end, two files download: `prices.csv` (for null-edge's Research lab) and
# `trades.csv` (for null-edge's Trade lab).
#
# Educational only. Not financial advice.

# %%
# Install libraries (Colab already has pandas/numpy/matplotlib).
import subprocess, sys
try:
    import yfinance  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "yfinance"], check=False)

# %%
# ============================ SETTINGS ============================
DATA_SOURCE = "yfinance"   # "yfinance", "csv", "databento" or "synthetic" (offline demo)
TICKER      = "NQ=F"       # Yahoo symbol: NQ=F, ES=F, SPY, QQQ, EURUSD=X, BTC-USD ...
INTERVAL    = "1h"         # "1d" (decades), "1h" (~2 years), "5m" (~60 days)
PERIOD      = "730d"       # "max" for daily, "730d" for 1h, "60d" for 5m
CSV_PATH    = "my_prices.csv"  # used when DATA_SOURCE = "csv"

# Event (module 3): "drop", "rise", "bo" (breakout above N-bar high), "bd", "vx" (range expansion)
EVENT     = "drop"
K         = 2.0     # size threshold in volatility units (drop/rise/vx)
N         = 20      # lookback for breakout events
HOLD      = 6       # bars held after entry (entry = next bar's open)
DIRECTION = 1       # 1 = long after event, -1 = short

# Context (module 4): "vol", "trend", "z", "comp", "hour", "wday"
CONTEXT       = "vol"
FILTER_BUCKET = None    # e.g. "Q1" to trade only the lowest-volatility quintile; None = no filter

COST_PCT     = 0.02     # round-trip cost in % of price (spread + commission + slippage)
POSITION_USD = 20000    # dollar size per trade, used for $ P&L
IN_SAMPLE    = 0.70     # first 70% of bars are in-sample
OPEN_VAULT   = False    # set True ONCE, when you're done tweaking, to see out-of-sample
# ===================================================================

# %%
import numpy as np, pandas as pd

def load_yfinance(ticker, interval, period):
    import yfinance as yf
    df = yf.download(ticker, period=period, interval=interval, auto_adjust=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if df.index.tz is not None:
        df.index = df.index.tz_convert("America/New_York").tz_localize(None)
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna()

def load_csv(path):
    df = pd.read_csv(path)
    df.columns = [c.strip().title() for c in df.columns]
    tcol = next(c for c in df.columns if c.lower() in ("date", "datetime", "time", "timestamp"))
    df.index = pd.to_datetime(df.pop(tcol))
    if "Volume" not in df: df["Volume"] = np.nan
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])

def load_databento(api_key, symbol="NQ.c.0", schema="ohlcv-1m",
                   start="2024-01-01", end="2024-03-31", dataset="GLBX.MDP3"):
    """Real CME futures history. New Databento accounts get $125 of free credits.
    Checks the cost first and asks before downloading."""
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "databento"], check=False)
    import databento as db
    client = db.Historical(api_key)
    kw = dict(dataset=dataset, symbols=[symbol], stype_in="continuous",
              schema=schema, start=start, end=end)
    cost = client.metadata.get_cost(**kw)
    print(f"Estimated cost: ${cost:.2f}")
    if input("Download? (y/n) ").strip().lower() != "y":
        raise SystemExit("Cancelled.")
    df = client.timeseries.get_range(**kw).to_df()
    df.index = df.index.tz_convert("America/New_York").tz_localize(None)
    df = df.rename(columns=str.title)
    return df[["Open", "High", "Low", "Close", "Volume"]]

def make_synthetic(days=120, per_day=78, seed=None):
    """Fake 5-minute market with a hidden rule: after a sharp drop, price tends to
    bounce in calm regimes and keep falling in volatile ones."""
    rng = np.random.default_rng(seed)
    n = days * per_day
    hi = False; reg = np.zeros(n + 20, bool); r = np.zeros(n + 20)
    for i in range(n + 20):
        if rng.random() < 0.004: hi = not hi
        reg[i] = hi; r[i] = rng.normal() * (0.0018 if hi else 0.0006)
    for i in range(20, n):
        sd = r[i-20:i].std()
        if r[i] < -2 * sd:
            r[i+1:i+7] += -0.00025 if reg[i] else 0.0005
    days_idx = pd.bdate_range("2025-01-02", periods=days)
    idx = [d + pd.Timedelta(minutes=570 + 5*b) for d in days_idx for b in range(per_day)]
    c = 20000 * np.cumprod(1 + r[:n]); o = np.r_[20000, c[:-1]]
    sig = np.where(reg[:n], 0.0018, 0.0006)
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(size=n)) * sig / 3)
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(size=n)) * sig / 3)
    return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c,
                         "Volume": rng.integers(800, 2000, n)}, index=pd.DatetimeIndex(idx))

if DATA_SOURCE == "yfinance":
    df = load_yfinance(TICKER, INTERVAL, PERIOD)
elif DATA_SOURCE == "csv":
    df = load_csv(CSV_PATH)
elif DATA_SOURCE == "databento":
    df = load_databento(input("Databento API key: ").strip())
else:
    df = make_synthetic()
df = df[~df.index.duplicated()].sort_index()
print(f"{len(df):,} bars from {df.index[0]} to {df.index[-1]}")
assert len(df) >= 320, "Need at least ~320 bars (warm-up uses ~280)."

# %% [markdown]
# ## Module 2: features (each value uses only data up to that bar's close)

# %%
c = df["Close"]
f = pd.DataFrame(index=df.index)
f["ret"]   = c.pct_change()
f["rng"]   = (df["High"] - df["Low"]) / c
f["sd20"]  = f["ret"].rolling(20).std(ddof=0)
f["ar20"]  = f["rng"].shift(1).rolling(20).mean()                     # average range of the PRIOR 20 bars
f["z20"]   = (c - c.rolling(20).mean()) / c.rolling(20).std(ddof=0)
f["trend"] = np.where(c > c.rolling(50).mean(), "Above 50-bar mean", "Below 50-bar mean")
f["comp"]  = ((df["High"].rolling(10).max() - df["Low"].rolling(10).min()) / c) / (10 * f["rng"].rolling(100).mean())
f["vol"]   = f["sd20"].rolling(251).apply(lambda w: (w[:-1] < w[-1]).mean() * 100, raw=True)  # volatility percentile
f["hour"]  = df.index.strftime("%H:00")
f["wday"]  = df.index.day_name().str[:3]
f["hiN"]   = df["High"].shift(1).rolling(N).max()
f["loN"]   = df["Low"].shift(1).rolling(N).min()
print(f[["ret", "sd20", "vol", "z20", "comp"]].describe().round(4))

# %% [markdown]
# ## Module 3: events, sampled without overlap

# %%
WARM = 280
n = len(df); split = int(n * IN_SAMPLE)
O = df["Open"].to_numpy(); C = c.to_numpy()

def is_event(i):
    r, sd_prev = f["ret"].iat[i], f["sd20"].iat[i-1]
    if EVENT == "drop": return r < -K * sd_prev
    if EVENT == "rise": return r > K * sd_prev
    if EVENT == "vx":   return f["rng"].iat[i] > K * f["ar20"].iat[i]
    if EVENT == "bo":   return C[i] > f["hiN"].iat[i] and C[i-1] <= f["hiN"].iat[i-1]
    if EVENT == "bd":   return C[i] < f["loN"].iat[i] and C[i-1] >= f["loN"].iat[i-1]

def events(start, end):
    out, last = [], -10**9
    for i in range(max(start, WARM), end):
        if i - last > HOLD and is_event(i):
            out.append(i); last = i
    return out

def fwd(i):  # enter next bar's open, exit at the close HOLD bars later
    return C[i + HOLD] / O[i + 1] - 1

def stats(a):
    a = np.asarray(a, float)
    if len(a) < 2: return dict(n=len(a), mean=np.nan, t=np.nan, win=np.nan)
    return dict(n=len(a), mean=a.mean(), t=a.mean() / (a.std(ddof=1) / np.sqrt(len(a))), win=(a > 0).mean())

is_ev = events(WARM, split - HOLD - 1)
base  = [DIRECTION * fwd(i) for i in range(WARM, split - HOLD - 1, HOLD)]
print(pd.DataFrame({"Every bar": stats(base), "Events only": stats([DIRECTION * fwd(i) for i in is_ev])}).T.round(5))

# %% [markdown]
# ## Module 4: context breakdown (in-sample)

# %%
numeric = CONTEXT in ("vol", "z", "comp")
if numeric:
    vals = f[CONTEXT].iloc[is_ev].dropna()
    edges = np.quantile(vals, [0.2, 0.4, 0.6, 0.8])
    def bucket(i):
        x = f[CONTEXT].iat[i]
        return None if np.isnan(x) else f"Q{int(np.searchsorted(edges, x, side='right')) + 1}"
else:
    def bucket(i): return f[CONTEXT].iat[i]

ctx = pd.DataFrame([{"bucket": bucket(i), "ret": DIRECTION * fwd(i)} for i in is_ev])
table = ctx.groupby("bucket")["ret"].apply(lambda s: pd.Series(stats(s))).unstack()
print(table.round(5))
print("Buckets with fewer than 30 events are mostly noise.")

# %% [markdown]
# ## Modules 5-6: backtest with costs, and a parameter grid (in-sample only)

# %%
def backtest(ev_list):
    rows = []
    for i in ev_list:
        if FILTER_BUCKET and bucket(i) != FILTER_BUCKET: continue
        r = DIRECTION * fwd(i) - COST_PCT / 100
        rows.append({"i": i, "time": df.index[i + 1], "ret": r, "usd": r * POSITION_USD})
    return pd.DataFrame(rows, columns=["i", "time", "ret", "usd"])

tr = backtest(is_ev)
s = stats(tr["ret"]); eq = tr["usd"].cumsum()
print(f"In-sample: {s['n']} trades, win {s['win']:.0%}, avg {s['mean']*100:.3f}%/trade, "
      f"t-stat {s['t']:.2f}, total ${eq.iloc[-1] if len(eq) else 0:,.0f}, "
      f"max DD ${(eq.cummax() - eq).max() if len(eq) else 0:,.0f}")

# Parameter grid: look for a broad plateau, not one lucky cell.
grid, variants = {}, 0
K0, H0 = K, HOLD
for k in (1.5, 2.0, 2.5, 3.0):
    for h in (3, 6, 12, 24):
        K, HOLD = k, h; variants += 1
        t = backtest(events(WARM, split - HOLD - 1))
        grid[(k, h)] = stats(t["ret"])["t"] if len(t) > 1 else np.nan
K, HOLD = K0, H0
print("\nt-stat by K (rows) and HOLD (columns):")
print(pd.Series(grid).unstack().round(2))
print(f"Variants tested in this grid: {variants}. Add them to your research journal and the scorecard.")

import os
OUT = "output"; os.makedirs(OUT, exist_ok=True)
IN_NOTEBOOK = "ipykernel" in sys.modules
try:
    import matplotlib
    if not IN_NOTEBOOK: matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    eq.reset_index(drop=True).plot(title="In-sample equity ($)", figsize=(9, 3))
    if IN_NOTEBOOK: plt.show()
    else: plt.savefig(os.path.join(OUT, "equity.png"), dpi=120, bbox_inches="tight"); print("Saved output/equity.png")
except Exception as e:
    print("Plot skipped:", e)

# %% [markdown]
# ## The vault: out-of-sample, once

# %%
oos = pd.DataFrame(columns=tr.columns)
if OPEN_VAULT:
    oos = backtest(events(split, n - HOLD - 2))
    so = stats(oos["ret"])
    held = so["n"] >= 10 and so["mean"] > 0 and so["mean"] >= 0.5 * s["mean"]
    print(f"Out-of-sample: {so['n']} trades, avg {so['mean']*100:.3f}%/trade, t-stat {so['t']:.2f}")
    print("HELD UP: move to paper trading." if held else "DID NOT HOLD UP: log it and move on. Don't re-tweak on this data.")
else:
    print("Vault closed. Set OPEN_VAULT = True once, when you're finished tweaking.")

# %% [markdown]
# ## Export for null-edge (Research lab + Trade lab)

# %%
prices = df.copy(); prices.index.name = "Date"
prices.to_csv(os.path.join(OUT, "prices.csv"), date_format="%Y-%m-%d %H:%M")

def export_rows(t, label):
    return pd.DataFrame({
        "Date/Time": t["time"].dt.strftime("%Y-%m-%d %H:%M"),
        "Profit USD": t["usd"].round(2),
        "Return pct": (t["ret"] * 100).round(4),
        "Sample": label,
        "Vol percentile": [round(f["vol"].iat[i]) if not np.isnan(f["vol"].iat[i]) else "" for i in t["i"]],
        "Trend": [f["trend"].iat[i].split()[0] for i in t["i"]],
        "Z-score": [round(f["z20"].iat[i], 2) for i in t["i"]],
        "Hour": [f["hour"].iat[i][:2] for i in t["i"]],
        "Context bucket": [bucket(i) for i in t["i"]],
    })

out = pd.concat([export_rows(tr, "in-sample")] + ([export_rows(oos, "out-of-sample")] if len(oos) else []))
out.to_csv(os.path.join(OUT, "trades.csv"), index=False)
print(f"Saved output/prices.csv ({len(prices):,} bars) and output/trades.csv ({len(out)} trades).")
try:
    from google.colab import files
    files.download(os.path.join(OUT, "prices.csv")); files.download(os.path.join(OUT, "trades.csv"))
except Exception:
    print("Files are in the output folder. Load them into null-edge (index.html).")
