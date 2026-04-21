"""
Alpha Factor 05 — Hurst Exponent (Long-Range Dependence / Fractal Structure)
=============================================================================
Idea
----
The **Hurst exponent** H measures the long-range memory of a time series:
  H = 0.5  → random walk (no memory, efficient market)
  H > 0.5  → persistent / trending (positive autocorrelation across lags)
  H < 0.5  → anti-persistent / mean-reverting (negative long-range dependence)

A rising Hurst exponent indicates the market is becoming more trend-persistent;
a falling Hurst exponent signals strengthening mean reversion.

We estimate H using the **R/S (Rescaled Range) method** over a rolling window,
then trade the *change* in H to anticipate regime transitions.

Signal definition
-----------------
  H_t = Hurst_RS(returns, window=40)
  signal_t = zscore(H_t, window=120)

H > 0.5 (z > 0) → trending regime → follow momentum → long signal
H < 0.5 (z < 0) → reverting regime → fade momentum → short signal

This factor is purely statistical (uses only the autocorrelation *structure*
not the direction of returns) → orthogonal to momentum, volume, and calendar.

References
----------
- Hurst, H.E. (1951) "Long-Term Storage Capacity of Reservoirs", ASCE
- Peters, E.E. (1994) "Fractal Market Analysis", Wiley
- Lo, A.W. (1991) "Long-term memory in stock market prices", Econometrica
"""

import numpy as np
import pandas as pd
from .factor_base import AlphaFactor, zscore


def hurst_rs(series: np.ndarray) -> float:
    """Estimate Hurst exponent via R/S analysis on the given return series."""
    n = len(series)
    if n < 10:
        return 0.5
    mean = series.mean()
    dev  = series - mean
    cum_dev = np.cumsum(dev)
    R = cum_dev.max() - cum_dev.min()
    S = series.std() + 1e-12
    if R == 0 or S == 0:
        return 0.5
    return np.log(R / S) / np.log(n)


class Alpha05RSIDivergence(AlphaFactor):
    def __init__(self, rs_window: int = 40, zscore_window: int = 120):
        super().__init__(
            name="Alpha05_HurstExponent",
            description=(
                f"Rolling Hurst exponent (R/S method, "
                f"rs_window={rs_window}, zscore={zscore_window})"
            ),
            reference=(
                "Hurst (1951) ASCE; "
                "Peters (1994) Fractal Market Analysis; "
                "Lo (1991) Econometrica"
            ),
        )
        self.rs_w = rs_window
        self.z_w  = zscore_window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        ret = df["close"].pct_change().fillna(0).values
        n   = len(ret)

        h_vals = np.full(n, np.nan)
        for i in range(self.rs_w, n):
            window = ret[i - self.rs_w: i]
            h_vals[i] = hurst_rs(window)

        h_series = pd.Series(h_vals, index=df.index)
        signal   = zscore(h_series, window=self.z_w)
        signal.name = self.name
        return signal
