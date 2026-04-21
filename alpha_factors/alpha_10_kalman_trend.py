"""
Alpha Factor 10 — Regime Volatility Ratio (VIX-like Regime Signal)
===================================================================
Idea
----
Markets cycle between **low-volatility trending regimes** and
**high-volatility mean-reverting regimes**.  This factor identifies
the current regime by comparing short-term realized volatility to
long-term realized volatility (a crypto-native VIX analogue).

Signal definition
-----------------
  RVol_short_t = std(returns, 5)    (5-bar realized volatility)
  RVol_long_t  = std(returns, 60)   (60-bar realized volatility)
  Vol_ratio_t  = RVol_short_t / RVol_long_t

  signal_t = -zscore(Vol_ratio_t, window=120)

Interpretation:
  Vol_ratio >> 1 → volatility spike → regime change / risk-off → sell
  Vol_ratio << 1 → calm, trending environment → long signal

This is orthogonal to all other factors as it captures regime *context*
rather than directional price signals.

References
----------
- Ang & Bekaert (2002) "Regime Switches in Interest Rates", JBES
- Moreira & Muir (2017) "Volatility-Managed Portfolios", JF
- Clenow, A. (2013) "Following the Trend", Wiley (Chapter 7)
"""

import numpy as np
import pandas as pd
from .factor_base import AlphaFactor, zscore


class Alpha10KalmanTrend(AlphaFactor):
    """Renamed class kept for import compatibility; logic is Vol-Ratio Regime."""

    def __init__(self, short_window: int = 5, long_window: int = 60,
                 zscore_window: int = 120):
        super().__init__(
            name="Alpha10_VolRegime",
            description=(
                f"Volatility regime ratio (short={short_window}, "
                f"long={long_window}), bearish when vol spikes"
            ),
            reference=(
                "Ang & Bekaert (2002) JBES; "
                "Moreira & Muir (2017) JF; "
                "Clenow (2013) Following the Trend"
            ),
        )
        self.short_w = short_window
        self.long_w  = long_window
        self.z_w     = zscore_window

    def compute(self, df: pd.DataFrame) -> pd.Series:
        ret = df["close"].pct_change()

        rvol_short = ret.rolling(self.short_w).std()
        rvol_long  = ret.rolling(self.long_w).std()

        vol_ratio = rvol_short / (rvol_long + 1e-12)

        # Negate: high vol ratio (spike) → risk-off → bearish signal
        signal = -zscore(vol_ratio, window=self.z_w)
        signal.name = self.name
        return signal
