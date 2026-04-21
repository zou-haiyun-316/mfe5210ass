"""
alpha_factors/factor_base.py
============================
Base class and shared utilities for all Alpha factors.

All factors receive a pandas DataFrame with columns:
  open, high, low, close, volume
indexed by datetime (UTC).

Each factor returns a pd.Series of float scores (same index as input).
Score convention:
  > 0  →  bullish (long signal)
  < 0  →  bearish (short signal)
  NaN  →  no signal (warm-up period)
"""

import numpy as np
import pandas as pd
from abc import ABC, abstractmethod


class AlphaFactor(ABC):
    """Abstract base class for all alpha factors."""

    def __init__(self, name: str, description: str, reference: str = ""):
        self.name = name
        self.description = description
        self.reference = reference

    @abstractmethod
    def compute(self, df: pd.DataFrame) -> pd.Series:
        """
        Compute factor signal from OHLCV data.

        Parameters
        ----------
        df : pd.DataFrame
            Must contain columns: open, high, low, close, volume

        Returns
        -------
        pd.Series
            Float signal values (positive = long, negative = short)
        """
        ...

    def __repr__(self):
        return f"<AlphaFactor: {self.name}>"


# ──────────────────────────────────────────────
#  Shared helper functions
# ──────────────────────────────────────────────

def zscore(series: pd.Series, window: int) -> pd.Series:
    """Rolling z-score normalization."""
    mu = series.rolling(window).mean()
    sd = series.rolling(window).std()
    return (series - mu) / (sd + 1e-12)


def rank_normalize(series: pd.Series) -> pd.Series:
    """Map values to [-1, 1] via rank percentile within rolling window.
    Here we use a simple global rank for back-test analysis."""
    pct = series.rank(pct=True)          # (0, 1]
    return (pct - 0.5) * 2              # → (-1, 1]


def winsorize(series: pd.Series, lower: float = 0.01, upper: float = 0.99) -> pd.Series:
    """Clip extreme values to [lower, upper] quantiles."""
    lo = series.quantile(lower)
    hi = series.quantile(upper)
    return series.clip(lo, hi)
