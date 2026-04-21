"""
Alpha Factor 09 — Amihud Illiquidity (Liquidity Premium)
=========================================================
Idea
----
The Amihud (2002) illiquidity ratio measures the price impact per unit of
trading volume.  Assets with *temporarily* high illiquidity tend to
**mean-revert** (over-reaction) and yield a liquidity premium over the
following period.

Signal definition
-----------------
  ILLIQ_t = |r_t| / Volume_t   (daily price impact)
  factor_signal_t = -zscore(rolling_avg(ILLIQ, 10), window=60)

Negative sign: high recent illiquidity → expect mean-reversion → sell signal.
Low recent illiquidity → market is liquid, trend more reliable → buy signal.

Note: this factor focuses on the *level* of liquidity, which is different
from volume momentum (Factor 03).

References
----------
- Amihud, Y. (2002) "Illiquidity and stock returns: Cross-section and
  time-series effects", JFMV
- Pastor & Stambaugh (2003) "Liquidity risk and expected stock returns", JPE
"""

import numpy as np
import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha09AmihudIlliquidity(AlphaFactor):
    def __init__(self, short_window: int = 10, long_window: int = 60):
        super().__init__(
            name="Alpha09_AmihudIlliquidity",
            description=(
                f"Amihud illiquidity ratio, short={short_window}, "
                f"long={long_window}"
            ),
            reference=(
                "Amihud (2002) JFMV; "
                "Pastor & Stambaugh (2003) JPE"
            ),
        )
        self.short_window = short_window
        self.long_window = long_window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        close  = df["close"]
        volume = df["volume"]

        r = close.pct_change().abs()
        illiq = r / (volume + 1e-12)           # |return| / volume

        illiq_smooth = illiq.rolling(self.short_window).mean()

        # Negate: high illiquidity → expect reversal / risk-off
        signal = -zscore(illiq_smooth, window=self.long_window)
        signal.name = self.name
        return signal
