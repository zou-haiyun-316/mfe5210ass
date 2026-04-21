"""
Alpha Factor 01 — Price Momentum (Cross-Sectional / Time-Series)
================================================================
Idea
----
Classic Jegadeesh & Titman (1993) momentum: assets that performed well
over the past 3–12 months tend to continue outperforming in the near term.

For crypto / CTA single-asset context we use a **time-series momentum**
(TSMOM) variant: the signal is the sign and magnitude of past N-day return.

Signal definition
-----------------
  signal_t = r_{t-skip, t-skip-window}
           = (close_{t-skip} / close_{t-skip-window}) - 1

where:
  window = 20  (look-back period, bars)
  skip   = 1   (skip last bar to avoid microstructure noise)

References
----------
- Jegadeesh & Titman, "Returns to Buying Winners and Selling Losers", JF 1993
- Moskowitz, Ooi & Pedersen, "Time series momentum", JFE 2012
"""

import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha01Momentum(AlphaFactor):
    def __init__(self, window: int = 20, skip: int = 1):
        super().__init__(
            name="Alpha01_Momentum",
            description=f"Time-series price momentum over {window} bars (skip {skip})",
            reference=(
                "Jegadeesh & Titman (1993) JF; "
                "Moskowitz, Ooi & Pedersen (2012) JFE"
            ),
        )
        self.window = window
        self.skip = skip

    def compute(self, df: pd.DataFrame) -> pd.Series:
        close = df["close"]
        # Return from (t - window - skip) to (t - skip)
        raw = close.shift(self.skip) / close.shift(self.window + self.skip) - 1
        # Z-score normalise over a rolling 60-bar window
        signal = zscore(raw, window=60)
        signal.name = self.name
        return signal
