# growth_labeling/create_growth_periods.py

import pandas as pd
import numpy as np

def _get_direction_flags(df: pd.DataFrame, mode: str = "ema_slow") -> pd.Series:
    """
    Returns a Series with values in {-1, 0, +1}
    """
    if mode == "ema_slow":
        cond_long = (df["Close"] > df["ema_slow"]) & (df["ema_fast"] > df["ema_slow"])
        cond_short = (df["Close"] < df["ema_slow"]) & (df["ema_fast"] < df["ema_slow"])
    else:
        cond_long = df["Close"] > df["ema_slow"]
        cond_short = df["Close"] < df["ema_slow"]

    dir_series = pd.Series(0, index=df.index, dtype=int)
    dir_series[cond_long] = 1
    dir_series[cond_short] = -1
    return dir_series


def _segment_direction_runs(dir_series: pd.Series):
    """
    Yields (start_idx_pos, end_idx_pos, direction)
    where positions are integer positions into the index.
    """
    starts = []
    ends = []
    dirs = []

    prev_dir = 0
    start_pos = None
    for i, d in enumerate(dir_series.to_numpy()):
        if d != prev_dir:
            # closing previous run
            if prev_dir != 0 and start_pos is not None:
                ends.append(i - 1)
                dirs.append(prev_dir)
                starts.append(start_pos)
            # start new if nonzero
            if d != 0:
                start_pos = i
        prev_dir = d

    # close last run
    if prev_dir != 0 and start_pos is not None:
        ends.append(len(dir_series) - 1)
        dirs.append(prev_dir)
        starts.append(start_pos)

    return list(zip(starts, ends, dirs))


def _check_segment(
    df: pd.DataFrame,
    start_pos: int,
    end_pos: int,
    params: dict,
) -> bool:
    """
    Returns True if segment passes growth rules.
    """
    min_len = params["min_len"]
    H = params["forward_horizon"]
    R_min = params["min_forward_ret"]
    P_min = params["min_persistence"]
    max_atr_pct = params.get("max_atr_pct", None)
    entry_check_n = params.get("entry_check_first_n", 0)
    max_initial_spread = params.get("max_initial_spread", None)

    seg_len = end_pos - start_pos + 1
    if seg_len < min_len:
        return False

    # forward return check (bounded by segment end)
    start_price = df["Close"].iloc[start_pos]
    horizon_pos = min(end_pos, start_pos + H)
    end_price = df["Close"].iloc[horizon_pos]
    fwd_ret = (end_price / start_price) - 1.0
    if fwd_ret < R_min:
        return False

    # persistence check
    seg_slice = df.iloc[start_pos : end_pos + 1]
    avg_persist = seg_slice["persistence_n"].mean()
    if avg_persist < P_min:
        return False

    # volatility sanity (optional)
    if max_atr_pct is not None:
        if seg_slice["atr_pct"].max() > max_atr_pct:
            return False

    # entryability (optional)
    if entry_check_n and max_initial_spread is not None:
        head_slice = df.iloc[start_pos : min(end_pos + 1, start_pos + entry_check_n)]
        # using ema_fast - ema_slow normalized by close
        spread = (head_slice["ema_fast"] - head_slice["ema_slow"]) / head_slice["Close"]
        if spread.max() > max_initial_spread:
            return False

    return True


def _apply_decay(length: int, floor: float = 0.2, mode: str = "linear"):
    """Return np.array of length `length` with decay 1.0 → floor."""
    if length == 1:
        return np.array([1.0], dtype=float)

    if mode == "linear":
        return np.linspace(1.0, floor, num=length, dtype=float)
    else:
        # simple exp
        x = np.arange(length, dtype=float)
        k = 1.5 / length  # rough
        vals = floor + (1.0 - floor) * np.exp(-k * x)
        return vals


def create_growth_labels(df: pd.DataFrame, params: dict) -> pd.DataFrame:
    """
    Main: takes DF with indicators, returns DF with:
      - is_growth (0/1)
      - growth_id (int / NaN)
      - growth_pos (int / NaN)
      - growth_score (float / NaN)
    """
    work = df.copy()

    dir_series = _get_direction_flags(work, mode=params.get("direction_mode", "ema_slow"))
    segments = _segment_direction_runs(dir_series)

    is_growth = pd.Series(0, index=work.index, dtype=int)
    growth_id = pd.Series(np.nan, index=work.index, dtype="float")
    growth_pos = pd.Series(np.nan, index=work.index, dtype="float")
    growth_score = pd.Series(np.nan, index=work.index, dtype="float")

    current_id = 0

    for (start_pos, end_pos, direction) in segments:
        if direction == 0:
            continue

        ok = _check_segment(work, start_pos, end_pos, params)
        if not ok:
            continue

        # accept segment
        current_id += 1
        length = end_pos - start_pos + 1
        scores = _apply_decay(length, floor=params["decay_floor"], mode=params["decay_mode"])

        idx_slice = work.index[start_pos : end_pos + 1]
        is_growth.loc[idx_slice] = 1
        growth_id.loc[idx_slice] = current_id
        growth_pos.loc[idx_slice] = np.arange(length)
        growth_score.loc[idx_slice] = scores

    work["is_growth"] = is_growth
    work["growth_id"] = growth_id
    work["growth_pos"] = growth_pos
    work["growth_score"] = growth_score

    return work
