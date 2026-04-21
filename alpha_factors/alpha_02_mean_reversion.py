"""
Alpha Factor 02 — Weekend / Day-of-Week Seasonality
=====================================================
Idea
----
The **day-of-week effect** is a well-documented calendar anomaly:
returns tend to be systematically different on certain weekdays.
For crypto (24/7 trading), Monday often shows a "catch-up" pattern,
while Friday tends to have profit-taking before the weekend.

This factor models the **conditional return expectation** based on
the day of week, measured as a z-scored deviation from the rolling mean.

Signal definition
-----------------
  For each bar t, we compute the day-of-week (0=Monday … 6=Sunday).
  We fit a rolling 90-day lookback, computing the average return for
  each weekday independently, then compare current bar's weekday average
  to the overall average:

  dow_premium_t = avg_return(weekday=d, last 90 days) - avg_return(all, last 90 days)
  signal_t = zscore(dow_premium, window=90)

This factor is purely calendar-based → orthogonal to all price/volume factors.

References
----------
- French (1980) "Stock Returns and the Weekend Effect", JFE
- Cross (1973) "The Behavior of Stock Prices on Fridays and Mondays", FAJ
- Borges (2009) "Calendar effects in stock markets: Critique of previous
  methodologies and recent evidence in European countries"
- Caporale & Plastun (2019) "The day of the week effect in the crypto
  currency market", Finance Research Letters
"""

import pandas as pd
import numpy as np
from .factor_base import AlphaFactor, zscore


class Alpha02MeanReversion(AlphaFactor):
    def __init__(self, lookback: int = 90):
        super().__init__(
            name="Alpha02_DayOfWeekSeasonality",
            description=(
                f"Day-of-week return seasonality premium "
                f"(lookback={lookback} bars)"
            ),
            reference=(
                "French (1980) JFE; "
                "Cross (1973) FAJ; "
                "Caporale & Plastun (2019) Finance Research Letters"
            ),
        )
        self.lookback = lookback

    def compute(self, df: pd.DataFrame) -> pd.Series:
        ret = df["close"].pct_change()

        # Day of week: 0=Monday … 6=Sunday
        dow = pd.Series(df.index.dayofweek, index=df.index)

        signal_vals = np.full(len(df), np.nan)

        for i in range(self.lookback, len(df)):
            window_ret = ret.iloc[i - self.lookback: i]
            window_dow = dow.iloc[i - self.lookback: i]
            overall_mean = window_ret.mean()
            current_dow  = dow.iloc[i]
            mask = window_dow == current_dow
            if mask.sum() < 3:
                continue
            dow_mean = window_ret[mask].mean()
            signal_vals[i] = dow_mean - overall_mean

        raw = pd.Series(signal_vals, index=df.index)
        signal = zscore(raw, window=self.lookback)
        signal.name = self.name
        return signal
