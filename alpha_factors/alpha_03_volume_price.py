"""
Alpha Factor 03 — Volume-Price Divergence (On-Balance Volume Momentum)
=======================================================================
Idea
----
On-Balance Volume (OBV) aggregates buying / selling pressure.
When OBV trend diverges from price trend it signals an impending reversal
or continuation (depending on direction).

Signal definition
-----------------
  OBV_t = cumsum( sign(r_t) * volume_t )
  signal_t = zscore(OBV, window=30) - zscore(close, window=30)

Positive signal: OBV rising faster than price → accumulation, bullish.
Negative signal: OBV falling faster than price → distribution, bearish.

References
----------
- Granville, J. (1963) "Granville's New Key to Stock Market Profits"
- Blume, Easley & O'Hara (1994) "Market Statistics and Technical Analysis:
  The Role of Volume", JF
"""

import numpy as np
import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha03VolumePriceDivergence(AlphaFactor):
    def __init__(self, window: int = 30):
        super().__init__(
            name="Alpha03_VolumePriceDivergence",
            description=(
                f"OBV momentum vs price momentum divergence (window={window})"
            ),
            reference=(
                "Granville (1963); "
                "Blume, Easley & O'Hara (1994) JF"
            ),
        )
        self.window = window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        close = df["close"]
        volume = df["volume"]
        r = close.pct_change()

        # OBV: add volume on up-days, subtract on down-days
        obv_delta = volume * np.sign(r)
        obv = obv_delta.cumsum()

        # Signal = OBV z-score minus price z-score
        z_obv   = zscore(obv,   window=self.window)
        z_price = zscore(close, window=self.window)
        signal  = z_obv - z_price
        signal.name = self.name
        return signal
