"""
alpha_factors package
=====================
Collection of 10 independent alpha factors for quantitative investment.

Factors
-------
  01 — Price Time-Series Momentum            (Jegadeesh & Titman 1993)
  02 — Day-of-Week Seasonality               (French 1980; Caporale 2019)
  03 — OBV Volume-Price Divergence           (Granville 1963; Blume 1994)
  04 — Lag-1 Return Autocorrelation          (Lo & MacKinlay 1988)
  05 — Hurst Exponent (R/S method)           (Hurst 1951; Peters 1994)
  06 — Overnight vs Intraday Return Gap      (Lou et al. 2019)
  07 — Williams %R Rate-of-Change            (Williams 1979)
  08 — Close Location Value (Intrabar)       (Chaikin 1981)
  09 — Amihud Illiquidity                    (Amihud 2002)
  10 — Volatility Regime Ratio               (Moreira & Muir 2017)

Quick import
------------
>>> from alpha_factors import ALL_FACTORS
>>> signals = {f.name: f.compute(df) for f in ALL_FACTORS}
"""

from .alpha_01_momentum            import Alpha01Momentum
from .alpha_02_mean_reversion      import Alpha02MeanReversion       # DayOfWeek
from .alpha_03_volume_price        import Alpha03VolumePriceDivergence
from .alpha_04_volatility_breakout import Alpha04VolatilityBreakout  # ReturnAC
from .alpha_05_rsi_divergence      import Alpha05RSIDivergence       # Hurst
from .alpha_06_overnight_gap       import Alpha06OvernightGap
from .alpha_07_high_low_range      import Alpha07HighLowRange        # Williams%R
from .alpha_08_macd_histogram      import Alpha08MACDHistogram       # IntrabarCLV
from .alpha_09_amihud_illiquidity  import Alpha09AmihudIlliquidity
from .alpha_10_kalman_trend        import Alpha10KalmanTrend         # VolRegime

ALL_FACTORS = [
    Alpha01Momentum(),
    Alpha02MeanReversion(),
    Alpha03VolumePriceDivergence(),
    Alpha04VolatilityBreakout(),
    Alpha05RSIDivergence(),
    Alpha06OvernightGap(),
    Alpha07HighLowRange(),
    Alpha08MACDHistogram(),
    Alpha09AmihudIlliquidity(),
    Alpha10KalmanTrend(),
]

__all__ = [
    "AlphaFactor",
    "Alpha01Momentum",
    "Alpha02MeanReversion",
    "Alpha03VolumePriceDivergence",
    "Alpha04VolatilityBreakout",
    "Alpha05RSIDivergence",
    "Alpha06OvernightGap",
    "Alpha07HighLowRange",
    "Alpha08MACDHistogram",
    "Alpha09AmihudIlliquidity",
    "Alpha10KalmanTrend",
    "ALL_FACTORS",
]
