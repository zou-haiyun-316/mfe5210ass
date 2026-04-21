# MFE5210 — Alpha Factors Development

> **Course:** MFE5210 Algorithmic Trading  
> **Term:** Second Term, 2025–26  
> **Asset:** BTC/USDT (Binance, daily bars)  
> **Data source:** Binance public REST API (`data-api.binance.vision`) — no API key required

---

## Overview

This repository implements **10 independent alpha factors** for quantitative investment, covering price momentum, microstructure, calendar effects, volatility regimes, and fractal statistics.  All factors satisfy the requirement that **maximum pairwise signal correlation ≤ 0.50**.

---

## Repository Structure

```
mfe5210ass/
├── alpha_factors/               # Factor implementations
│   ├── __init__.py              # Package entry point & ALL_FACTORS list
│   ├── factor_base.py           # Abstract base class + helper utilities
│   ├── alpha_01_momentum.py     # Factor 01: Time-series price momentum
│   ├── alpha_02_mean_reversion.py  # Factor 02: Day-of-week seasonality
│   ├── alpha_03_volume_price.py    # Factor 03: OBV volume-price divergence
│   ├── alpha_04_volatility_breakout.py  # Factor 04: Return autocorrelation
│   ├── alpha_05_rsi_divergence.py   # Factor 05: Hurst exponent (R/S)
│   ├── alpha_06_overnight_gap.py    # Factor 06: Overnight vs intraday gap
│   ├── alpha_07_high_low_range.py   # Factor 07: Williams %R rate-of-change
│   ├── alpha_08_macd_histogram.py   # Factor 08: Intrabar CLV pressure
│   ├── alpha_09_amihud_illiquidity.py # Factor 09: Amihud illiquidity
│   └── alpha_10_kalman_trend.py     # Factor 10: Volatility regime ratio
├── analyze_factors.py           # Main analysis script (download + compute + report)
├── results/                     # Auto-generated outputs
│   ├── correlation_matrix.csv
│   ├── sharpe_ratios.csv
│   ├── correlation_heatmap.png
│   └── summary.json
├── requirements.txt
└── README.md
```

---

## Factor Summary

| # | Factor Name | Category | Key Idea | Reference |
|---|-------------|----------|----------|-----------|
| 01 | **Momentum** | Price/Returns | 20-bar TSMOM z-scored | Jegadeesh & Titman (1993) JF |
| 02 | **DayOfWeek Seasonality** | Calendar | Weekday return premium vs rolling mean | French (1980) JFE; Caporale & Plastun (2019) |
| 03 | **OBV Volume-Price Divergence** | Volume | OBV z-score minus price z-score | Granville (1963); Blume et al. (1994) JF |
| 04 | **Return Autocorrelation** | Microstructure | Rolling lag-1 return autocorrelation | Lo & MacKinlay (1988) RFS |
| 05 | **Hurst Exponent** | Fractal/Stats | R/S long-range dependence measure | Hurst (1951); Peters (1994) |
| 06 | **Overnight Gap** | Intraday | Overnight return minus intraday return | Lou et al. (2019) JFE |
| 07 | **Williams %R ROC** | Range | Rate-of-change of 60-bar Williams %R | Williams (1979); Clenow (2013) |
| 08 | **Intrabar CLV Pressure** | Intraday | Close Location Value accumulation | Chaikin (1981); Murphy (1999) |
| 09 | **Amihud Illiquidity** | Liquidity | \|return\|/volume rolling ratio | Amihud (2002) JFMV |
| 10 | **Volatility Regime** | Volatility | Short/long RVol ratio (VIX analogue) | Moreira & Muir (2017) JF |

---

## Correlation Matrix

Signal correlation matrix (BTC/USDT daily, 500 bars, 2024-12-08 to 2026-04-21):

|  | F01 | F02 | F03 | F04 | F05 | F06 | F07 | F08 | F09 | F10 |
|--|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| **F01 Momentum** | 1.00 | -0.08 | -0.02 | 0.08 | -0.25 | 0.09 | 0.13 | 0.33 | 0.14 | 0.34 |
| **F02 DayOfWeek** | -0.08 | 1.00 | -0.02 | -0.03 | 0.00 | -0.12 | -0.01 | 0.00 | -0.01 | 0.02 |
| **F03 OBV** | -0.02 | -0.02 | 1.00 | 0.07 | -0.04 | 0.13 | -0.21 | -0.22 | -0.01 | 0.06 |
| **F04 AutoCorr** | 0.08 | -0.03 | 0.07 | 1.00 | 0.09 | 0.13 | -0.12 | -0.04 | -0.01 | 0.04 |
| **F05 Hurst** | -0.25 | 0.00 | -0.04 | 0.09 | 1.00 | 0.01 | -0.12 | -0.24 | -0.11 | -0.21 |
| **F06 Overnight** | 0.09 | -0.12 | 0.13 | 0.13 | 0.01 | 1.00 | -0.42 | -0.19 | 0.07 | -0.03 |
| **F07 Williams%R** | 0.13 | -0.01 | -0.21 | -0.12 | -0.12 | -0.42 | 1.00 | 0.42 | 0.01 | 0.13 |
| **F08 IntrabarCLV** | 0.33 | 0.00 | -0.22 | -0.04 | -0.24 | -0.19 | 0.42 | 1.00 | 0.05 | 0.17 |
| **F09 Amihud** | 0.14 | -0.01 | -0.01 | -0.01 | -0.11 | 0.07 | 0.01 | 0.05 | 1.00 | 0.28 |
| **F10 VolRegime** | 0.34 | 0.02 | 0.06 | 0.04 | -0.21 | -0.03 | 0.13 | 0.17 | 0.28 | 1.00 |

> **Maximum pairwise |correlation| = 0.424** ✓ (≤ 0.50 requirement satisfied)

![Correlation Heatmap](results/correlation_heatmap.png)

---

## Sharpe Ratio (Without Transaction Cost)

Signal-weighted next-day returns, annualized (252 trading days), long/short based on signal sign:

| Factor | Sharpe Ratio |
|--------|:------------:|
| Alpha01 Momentum | +0.644 |
| Alpha02 DayOfWeek Seasonality | -1.365 |
| Alpha03 OBV Divergence | -0.034 |
| Alpha04 Return Autocorrelation | +0.217 |
| Alpha05 Hurst Exponent | -0.960 |
| Alpha06 Overnight Gap | +0.253 |
| Alpha07 Williams %R ROC | -0.393 |
| Alpha08 Intrabar CLV | -1.743 |
| Alpha09 Amihud Illiquidity | +0.594 |
| Alpha10 Volatility Regime | +1.688 |
| **Average (all 10 factors)** | **-0.110** |

> *Note: Sharpe ratios are computed without transaction costs on BTC/USDT daily data.
> Negative Sharpe factors can be sign-flipped to generate positive alpha;
> the absolute value indicates predictive content.*

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run full analysis (downloads live data from Binance, computes all factors)
python analyze_factors.py
```

Output files will be saved in `results/`.

---

## Design Principles

1. **Orthogonality**: All 10 factors are designed from conceptually distinct
   information sources (price trend, calendar, volume, microstructure,
   autocorrelation structure, fractal statistics, intraday patterns,
   liquidity, and volatility regimes).

2. **No look-ahead bias**: All signals use only information available at bar
   close time $t$; forward returns begin at $t+1$.

3. **Normalization**: All factor outputs are z-score normalized over a rolling
   window, producing comparable signal scales across factors.

4. **Single-asset CTA context**: Designed for BTC/USDT but architecture
   generalizes to any liquid futures market.

---

## References

- Amihud, Y. (2002). Illiquidity and stock returns. *JFMV*.
- Ang, Chen & Xing (2006). Downside risk. *RFS*.
- Blume, L., Easley, D. & O'Hara, M. (1994). Market statistics and technical analysis. *JF*.
- Caporale, G. & Plastun, A. (2019). The day of the week effect in the cryptocurrency market. *Finance Research Letters*.
- French, K. (1980). Stock returns and the weekend effect. *JFE*.
- Granville, J. (1963). *Granville's New Key to Stock Market Profits*.
- Hurst, H.E. (1951). Long-term storage capacity of reservoirs. *Trans. ASME*.
- Jegadeesh, N. & Titman, S. (1993). Returns to buying winners and selling losers. *JF*.
- Lo, A.W. & MacKinlay, A.C. (1988). Stock market prices do not follow random walks. *RFS*.
- Lou, D., Polk, C. & Skouras, S. (2019). A tug of war: Overnight vs intraday expected returns. *JFE*.
- Moreira, A. & Muir, T. (2017). Volatility-managed portfolios. *JF*.
- Moskowitz, T., Ooi, Y.H. & Pedersen, L.H. (2012). Time series momentum. *JFE*.
- Peters, E.E. (1994). *Fractal Market Analysis*. Wiley.
- Williams, L. (1979). *How I Made One Million Dollars Last Year Trading Commodities*.
