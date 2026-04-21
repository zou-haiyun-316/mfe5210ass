"""
Alpha Factor 04 — Return Autocorrelation (Serial Correlation Structure)
========================================================================
Idea
----
Return **autocorrelation** at lag-1 captures whether the market is in a
trending (positive autocorrelation) or mean-reverting (negative
autocorrelation) micro-structure regime.

This is fundamentally different from:
  - Alpha01: level of momentum (cumulative return)
  - Alpha02: microstructure spread (high-low ratio)
  - Alpha10: volatility ratio (level of vol spike)

Signal definition
-----------------
  r_t = close_t / close_{t-1} - 1
  AC1_t = rolling_corr(r_t, r_{t-1}, window=30)   (lag-1 autocorrelation)
  signal_t = zscore(AC1_t, window=120)

Positive AC1 → trending market → align with trend (long if AC1 rising).
Negative AC1 → reverting market → contrarian position needed.

Here we use AC1 as a *confirmatory* overlay signal: higher AC1 means the
recent momentum direction is more likely to continue.

References
----------
- Lo & MacKinlay (1988) "Stock Market Prices Do Not Follow Random Walks:
  Evidence from a Simple Specification Test", RFS
- Poterba & Summers (1988) "Mean Reversion in Stock Prices", JFE
- Khandani & Lo (2011) "What Happened to the Quants in August 2007?", JIM
"""

import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha04VolatilityBreakout(AlphaFactor):
    def __init__(self, ac_window: int = 30, zscore_window: int = 120):
        super().__init__(
            name="Alpha04_ReturnAutocorrelation",
            description=(
                f"Lag-1 return autocorrelation (AC window={ac_window}, "
                f"zscore window={zscore_window})"
            ),
            reference=(
                "Lo & MacKinlay (1988) RFS; "
                "Poterba & Summers (1988) JFE; "
                "Khandani & Lo (2011) JIM"
            ),
        )
        self.ac_w = ac_window
        self.z_w  = zscore_window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        ret   = df["close"].pct_change()
        ret_l = ret.shift(1)

        # Rolling Pearson correlation between r_t and r_{t-1}
        ac1 = ret.rolling(self.ac_w).corr(ret_l)

        signal = zscore(ac1, window=self.z_w)
        signal.name = self.name
        return signal
