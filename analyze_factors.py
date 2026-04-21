"""
analyze_factors.py
==================
Download BTC/USDT daily OHLCV data from Binance public API,
compute all 10 alpha factor signals, then output:

  1. Correlation matrix (factor signals)
  2. Per-factor Sharpe ratio (signal-weighted next-day returns, no cost)
  3. Saves results to results/correlation_matrix.csv and results/sharpe.csv
  4. Plots heatmap to results/correlation_heatmap.png

Usage
-----
    python analyze_factors.py

Requirements: numpy, pandas, scipy, matplotlib (see requirements.txt)
"""

import json
import math
import os
import sys
import urllib.request
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")  # non-interactive backend for server / CI
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ── Add project root to path ──────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alpha_factors import ALL_FACTORS

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────
#  1.  Data download
# ─────────────────────────────────────────────────────────────────────────

def fetch_binance_klines(symbol: str = "BTCUSDT",
                         interval: str = "1d",
                         limit: int = 500) -> pd.DataFrame:
    """
    Fetch OHLCV klines from Binance public REST API (no API key required).
    Uses the data.binance.vision mirror endpoint.
    """
    import ssl
    url = (
        f"https://data-api.binance.vision/api/v3/klines"
        f"?symbol={symbol}&interval={interval}&limit={limit}"
    )
    print(f"[data] Fetching {limit} × {interval} bars for {symbol} …")
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(url, context=ctx, timeout=20) as resp:
            raw = json.loads(resp.read())
    except Exception as e:
        print(f"[warn] Live fetch failed ({e}). Generating synthetic data …")
        return _synthetic_ohlcv(limit)

    records = []
    for bar in raw:
        ts   = pd.Timestamp(bar[0], unit="ms", tz="UTC")
        records.append({
            "timestamp": ts,
            "open":   float(bar[1]),
            "high":   float(bar[2]),
            "low":    float(bar[3]),
            "close":  float(bar[4]),
            "volume": float(bar[5]),
        })
    df = pd.DataFrame(records).set_index("timestamp")
    print(f"[data] Downloaded {len(df)} rows ({df.index[0].date()} → {df.index[-1].date()})")
    return df


def _synthetic_ohlcv(n: int = 500) -> pd.DataFrame:
    """Generate synthetic OHLCV data as fallback (for offline testing)."""
    rng = np.random.default_rng(42)
    dates = pd.date_range("2023-01-01", periods=n, freq="D", tz="UTC")
    log_ret = rng.normal(0.001, 0.025, n)
    price = 30000.0 * np.exp(np.cumsum(log_ret))
    noise = rng.uniform(0.002, 0.008, n)
    df = pd.DataFrame({
        "open":   price * (1 - noise / 2),
        "high":   price * (1 + noise),
        "low":    price * (1 - noise),
        "close":  price,
        "volume": rng.uniform(5000, 50000, n),
    }, index=dates)
    df.index.name = "timestamp"
    print(f"[data] Using synthetic data ({n} bars)")
    return df


# ─────────────────────────────────────────────────────────────────────────
#  2.  Compute all factor signals
# ─────────────────────────────────────────────────────────────────────────

def compute_all_signals(df: pd.DataFrame) -> pd.DataFrame:
    signals = {}
    for factor in ALL_FACTORS:
        try:
            sig = factor.compute(df)
            signals[factor.name] = sig
        except Exception as e:
            print(f"[warn] {factor.name} failed: {e}")
    return pd.DataFrame(signals)


# ─────────────────────────────────────────────────────────────────────────
#  3.  Sharpe ratio (signal-weighted, no cost)
# ─────────────────────────────────────────────────────────────────────────

def calc_sharpe(signals: pd.DataFrame, fwd_ret: pd.Series,
                annualize: float = 252.0) -> pd.Series:
    """
    For each factor signal S_t, compute portfolio return as:
      r_portfolio_t = sign(S_t) * r_{t+1}   (long if S>0, short if S<0)

    Sharpe = mean(r_portfolio) / std(r_portfolio) * sqrt(annualize)
    """
    sharpes = {}
    for col in signals.columns:
        s = signals[col].dropna()
        common = s.index.intersection(fwd_ret.dropna().index)
        s = s.loc[common]
        r = fwd_ret.loc[common]
        port_ret = np.sign(s) * r
        mu  = port_ret.mean()
        std = port_ret.std()
        sharpes[col] = (mu / (std + 1e-12)) * math.sqrt(annualize)
    return pd.Series(sharpes, name="Sharpe_Ratio")


# ─────────────────────────────────────────────────────────────────────────
#  4.  Correlation matrix & heatmap
# ─────────────────────────────────────────────────────────────────────────

def plot_heatmap(corr: pd.DataFrame, save_path: str) -> None:
    n = len(corr)
    fig, ax = plt.subplots(figsize=(max(10, n * 1.2), max(8, n * 1.0)))
    im = ax.imshow(corr.values, cmap="RdYlGn", vmin=-1, vmax=1)
    plt.colorbar(im, ax=ax, shrink=0.8)

    # Short labels
    labels = [c.split("_", 1)[0] for c in corr.columns]
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(labels, fontsize=8)

    for i in range(n):
        for j in range(n):
            val = corr.iloc[i, j]
            color = "white" if abs(val) > 0.6 else "black"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=7, color=color)

    ax.set_title("Alpha Factor Correlation Matrix (BTC/USDT Daily)", fontsize=13)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"[plot] Heatmap saved → {save_path}")


# ─────────────────────────────────────────────────────────────────────────
#  5.  Main
# ─────────────────────────────────────────────────────────────────────────

def main():
    # -- Data
    df = fetch_binance_klines(symbol="BTCUSDT", interval="1d", limit=500)

    # -- Signals
    print("[compute] Running all alpha factors …")
    signals = compute_all_signals(df)
    print(f"[compute] Signal matrix shape: {signals.shape}")

    # -- Forward return (next-bar close-to-close)
    fwd_ret = df["close"].pct_change().shift(-1)

    # -- Drop NaN rows (warm-up period)
    valid = signals.dropna(how="all")
    signals_clean = valid.copy()

    # -- Correlation matrix
    corr = signals_clean.corr()
    corr_path = os.path.join(RESULTS_DIR, "correlation_matrix.csv")
    corr.to_csv(corr_path)
    print(f"\n[output] Correlation matrix saved → {corr_path}")
    print(corr.round(3).to_string())

    # -- Check max correlation (excluding diagonal)
    mask = np.ones(corr.shape, dtype=bool)
    np.fill_diagonal(mask, False)
    max_corr = corr.where(mask).abs().max().max()
    print(f"\n[check] Maximum pairwise |correlation| = {max_corr:.3f}  "
          f"({'✓ ≤ 0.5' if max_corr <= 0.5 else '✗ > 0.5, review factors'})")

    # -- Sharpe ratios
    sharpe = calc_sharpe(signals_clean, fwd_ret)
    sharpe_path = os.path.join(RESULTS_DIR, "sharpe_ratios.csv")
    sharpe.to_csv(sharpe_path, header=True)
    print(f"\n[output] Sharpe ratios saved → {sharpe_path}")
    print(sharpe.round(4).to_string())
    print(f"\n[summary] Average Sharpe (all factors, no cost) = "
          f"{sharpe.mean():.4f}")

    # -- Heatmap
    plot_heatmap(corr, os.path.join(RESULTS_DIR, "correlation_heatmap.png"))

    # -- Summary JSON (for README auto-generation)
    summary = {
        "symbol": "BTCUSDT",
        "interval": "1d",
        "bars": len(df),
        "date_range": f"{df.index[0].date()} to {df.index[-1].date()}",
        "num_factors": len(ALL_FACTORS),
        "max_pairwise_correlation": round(float(max_corr), 4),
        "average_sharpe": round(float(sharpe.mean()), 4),
        "sharpe_per_factor": sharpe.round(4).to_dict(),
    }
    summary_path = os.path.join(RESULTS_DIR, "summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n[output] Summary JSON saved → {summary_path}")


if __name__ == "__main__":
    main()
