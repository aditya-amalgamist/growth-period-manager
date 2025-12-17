# growth_labeling/add_indicators.py

import pandas as pd
import numpy as np

def ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False).mean()

def add_base_indicators(
    df: pd.DataFrame,
    ema_fast: int = 9,
    ema_slow: int = 21,
    atr_len: int = 14,
    persistence_window: int = 6,
) -> pd.DataFrame:
    """
    Adds:
      - ema_fast, ema_slow
      - ema_fast_slope
      - atr, atr_pct
      - persistence_n (% close > ema_fast over last N bars)
    Assumes columns: Open, High, Low, Close, Volume
    """
    work = df.copy()

    # EMAs
    work["ema_fast"] = ema(work["Close"], ema_fast)
    work["ema_slow"] = ema(work["Close"], ema_slow)

    # slope of fast EMA
    work["ema_fast_slope"] = work["ema_fast"].diff()

    # ATR
    high_low = work["High"] - work["Low"]
    high_close = (work["High"] - work["Close"].shift()).abs()
    low_close = (work["Low"] - work["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    work["atr"] = tr.rolling(atr_len, min_periods=1).mean()
    work["atr_pct"] = work["atr"] / work["Close"]

    # persistence
    above_fast = (work["Close"] > work["ema_fast"]).astype(float)
    work["persistence_n"] = (
        above_fast.rolling(persistence_window, min_periods=1).mean()
    )

    return work
