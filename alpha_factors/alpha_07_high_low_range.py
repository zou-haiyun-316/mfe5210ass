"""
Alpha Factor 07 — High-Low Range Momentum (Donchian Channel Position)
======================================================================
Idea
----
The Donchian channel (N-day high / N-day low) captures breakout momentum.
A price near its N-day high suggests strength; near its N-day low suggests
weakness.  This factor is **independent** from Bollinger (which uses std),
as it is purely based on extreme prices, not volatility.

Signal definition
-----------------
Instead of a simple channel position (which overlaps with Bollinger bands),
we use **Williams %R** on a *longer* 60-bar horizon and then compute its
**rate-of-change** (momentum of the momentum indicator):

  Williams_%R_t = (max(high,60) - close_t) / (max(high,60) - min(low,60))  ∈ [0,1]
  signal_t = -zscore(d/dt(Williams_%R), window=40)

The rate-of-change of %R captures turning points in the channel position,
making this factor conceptually orthogonal to raw channel level (Bollinger).

References
----------
- Williams, L. (1979) "How I Made One Million Dollars Last Year Trading
  Commodities"
- Clenow, A. (2013) "Following the Trend", Wiley
"""

import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha07HighLowRange(AlphaFactor):
    def __init__(self, window: int = 60):
        super().__init__(
            name="Alpha07_HighLowRange",
            description=(
                f"Williams %R rate-of-change signal (window={window})"
            ),
            reference=(
                "Williams (1979); "
                "Clenow (2013) Following the Trend"
            ),
        )
        self.window = window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        high  = df["high"]
        low   = df["low"]
        close = df["close"]

        hh = high.rolling(self.window).max()
        ll = low.rolling(self.window).min()

        # Williams %R ∈ [0,1] (0 = at high, 1 = at low)
        pct_r = (hh - close) / (hh - ll + 1e-12)

        # Rate-of-change of %R: captures momentum reversal
        roc = pct_r.diff(5)

        # Negate: rising %R (price falling from high) → sell signal
        signal = -zscore(roc, window=40)
        signal.name = self.name
        return signal
