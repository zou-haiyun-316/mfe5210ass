"""
Alpha Factor 08 — Intrabar Buying Pressure (Close Location Value)
=================================================================
Idea
----
The **Close Location Value (CLV)** measures where the closing price falls
within the day's high-low range.  It captures *intrabar* buying or selling
pressure — independent of the direction of price over multiple bars.

A close near the high-of-day suggests strong intraday buying pressure;
a close near the low-of-day suggests strong intraday selling pressure.

Signal definition
-----------------
  CLV_t = (close_t - low_t) / (high_t - low_t + ε) * 2 - 1  ∈ [-1, +1]
  CLV = +1: closed at the high  → bullish intraday pressure
  CLV = -1: closed at the low   → bearish intraday pressure

  signal_t = zscore(rolling_sum(CLV, 10), window=60)

  The rolling sum (Accumulation/Distribution accumulation) captures
  sustained buying or selling pressure over 10 bars.

Key: This factor uses only intrabar prices (open/high/low/close ratio),
not the direction of multi-bar price changes → orthogonal to momentum factors.

References
----------
- Williams, L. (1972) "How I Made One Million Dollars" (Williams AD)
- Chaikin, M. (1981, extended Accumulation/Distribution)
- Murphy, J. (1999) "Technical Analysis of the Financial Markets"
"""

import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha08MACDHistogram(AlphaFactor):
    """Renamed class kept for import compatibility; logic is CLV/AD signal."""

    def __init__(self, clv_window: int = 10, zscore_window: int = 60):
        super().__init__(
            name="Alpha08_IntrabarPressure",
            description=(
                f"Close Location Value (CLV) Accumulation/Distribution, "
                f"sum_window={clv_window}, zscore_window={zscore_window}"
            ),
            reference=(
                "Williams (1972) AD oscillator; "
                "Chaikin (1981); "
                "Murphy (1999) Technical Analysis"
            ),
        )
        self.clv_window = clv_window
        self.zscore_window = zscore_window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        high  = df["high"]
        low   = df["low"]
        close = df["close"]

        # Close Location Value: where did close land within the bar?
        clv = (close - low) / (high - low + 1e-12) * 2 - 1  # ∈ [-1, +1]

        # Accumulate over rolling window (captures sustained pressure)
        ad_smooth = clv.rolling(self.clv_window).sum()

        signal = zscore(ad_smooth, window=self.zscore_window)
        signal.name = self.name
        return signal
