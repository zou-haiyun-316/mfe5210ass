"""
Alpha Factor 06 — Overnight / Intraday Return Decomposition
=============================================================
Idea
----
Academic research shows that **overnight returns** (close→open) and
**intraday returns** (open→close) have different autocorrelation
structures.  Overnight returns tend to be more informative (carry
informed trader activity) while intraday returns contain more noise.

Signal definition
-----------------
  overnight_t = open_t  / close_{t-1} - 1    (gap up / gap down)
  intraday_t  = close_t / open_t - 1          (day session return)
  spread_t    = overnight_t - intraday_t

  signal_t = zscore(spread, window=30)

Positive spread (overnight up, intraday flat/down) → informed buying.
Negative spread → overnight gap fills intraday → fade the gap.

References
----------
- Lou, Polk & Skouras (2019) "A tug of war: Overnight versus intraday
  expected returns", JFE
- Branch & Ma (2012) "The overnight return: One more anomaly", JFQA
"""

import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha06OvernightGap(AlphaFactor):
    def __init__(self, window: int = 30):
        super().__init__(
            name="Alpha06_OvernightGap",
            description=(
                f"Overnight vs intraday return spread (window={window})"
            ),
            reference=(
                "Lou, Polk & Skouras (2019) JFE; "
                "Branch & Ma (2012) JFQA"
            ),
        )
        self.window = window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        close = df["close"]
        open_ = df["open"]

        overnight = open_ / close.shift(1) - 1   # gap
        intraday  = close / open_ - 1             # day session

        spread = overnight - intraday
        signal = zscore(spread, window=self.window)
        signal.name = self.name
        return signal
