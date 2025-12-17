# growth_labeling/zigzag_growth.py

import pandas as pd
import numpy as np
from add_indicators import add_base_indicators


def find_zigzag_points(series: pd.Series, threshold: float = 0.01) -> pd.DataFrame:
    points = {'type': [], 'index': [], 'value': []}
    if series.empty:
        return pd.DataFrame(points)

    last_point_val = series.iloc[0]
    last_point_idx = series.index[0]
    direction = 0

    for i in range(1, len(series)):
        current_val = series.iloc[i]
        current_idx = series.index[i]

        if direction == 0:
            if current_val / last_point_val > 1 + threshold:
                points['type'].append('Trough')
                points['index'].append(last_point_idx)
                points['value'].append(last_point_val)
                direction = 1
                last_point_val = current_val
                last_point_idx = current_idx
            elif current_val / last_point_val < 1 - threshold:
                points['type'].append('Peak')
                points['index'].append(last_point_idx)
                points['value'].append(last_point_val)
                direction = -1
                last_point_val = current_val
                last_point_idx = current_idx

        elif direction == 1:
            if current_val > last_point_val:
                last_point_val = current_val
                last_point_idx = current_idx
            elif current_val / last_point_val < 1 - threshold:
                points['type'].append('Peak')
                points['index'].append(last_point_idx)
                points['value'].append(last_point_val)
                direction = -1
                last_point_val = current_val
                last_point_idx = current_idx

        elif direction == -1:
            if current_val < last_point_val:
                last_point_val = current_val
                last_point_idx = current_idx
            elif current_val / last_point_val > 1 + threshold:
                points['type'].append('Trough')
                points['index'].append(last_point_idx)
                points['value'].append(last_point_val)
                direction = 1
                last_point_val = current_val
                last_point_idx = current_idx

    return pd.DataFrame(points)


def _apply_decay(length: int, floor: float = 0.2, mode: str = "linear") -> np.ndarray:
    if length == 1:
        return np.array([1.0])
    if mode == "linear":
        return np.linspace(1.0, floor, num=length, dtype=float)
    x = np.arange(length, dtype=float)
    k = 1.5 / length
    return floor + (1.0 - floor) * np.exp(-k * x)


def label_from_zigzag(
    df: pd.DataFrame,
    price_col: str = "Close",
    threshold: float = 0.01,
    min_len: int = 1,
    decay_floor: float = 0.2,
    decay_mode: str = "linear",
    smoothing_period: int = 5,
    add_indics: bool = True,
    indic_params: dict | None = None,
    label_down_legs: bool = False,
) -> pd.DataFrame:
    """
    Create growth-like labels using a ZigZag logic with optional price smoothing.
    1. Smooth Close prices using rolling mean (smoothing_period)
    2. Run zigzag on smoothed series
    3. Label each leg between pivots as growth period (up or down)

    Returns dataframe with:
        - growth columns (is_growth, growth_id, growth_pos, growth_score) for up-legs
        - downtrend columns (is_downtrend, downtrend_id, downtrend_pos, downtrend_score)
    If label_down_legs=True the down legs also populate the growth_* columns to keep
    legacy consumers working without changes.
    """
    work = df.copy().sort_index()

    if price_col not in work.columns:
        raise ValueError(f"price_col '{price_col}' not found in DataFrame")

    # --- Step 1: Apply smoothing ---
    if smoothing_period > 1:
        work["smooth_price"] = (
            work[price_col].rolling(window=smoothing_period, min_periods=1).mean()
        )
        series_to_use = work["smooth_price"]
    else:
        series_to_use = work[price_col]

    # --- Step 2: Optionally add indicators for evaluator compatibility ---
    if add_indics:
        base_params = {
            "ema_fast": 9,
            "ema_slow": 21,
            "atr_len": 14,
            "persistence_window": 6,
        }
        if indic_params:
            base_params.update(indic_params)
        work = add_base_indicators(
            work,
            ema_fast=base_params["ema_fast"],
            ema_slow=base_params["ema_slow"],
            atr_len=base_params["atr_len"],
            persistence_window=base_params["persistence_window"],
        )

    # --- Step 3: Detect zigzag pivots ---
    pivots = find_zigzag_points(series_to_use, threshold=threshold)

    is_growth = pd.Series(0, index=work.index, dtype=int)
    growth_id = pd.Series(np.nan, index=work.index, dtype="float")
    growth_pos = pd.Series(np.nan, index=work.index, dtype="float")
    growth_score = pd.Series(np.nan, index=work.index, dtype="float")

    is_downtrend = pd.Series(0, index=work.index, dtype=int)
    downtrend_id = pd.Series(np.nan, index=work.index, dtype="float")
    downtrend_pos = pd.Series(np.nan, index=work.index, dtype="float")
    downtrend_score = pd.Series(np.nan, index=work.index, dtype="float")

    if pivots.empty or len(pivots) < 2:
        work["is_growth"] = is_growth
        work["growth_id"] = growth_id
        work["growth_pos"] = growth_pos
        work["growth_score"] = growth_score
        work["is_downtrend"] = is_downtrend
        work["downtrend_id"] = downtrend_id
        work["downtrend_pos"] = downtrend_pos
        work["downtrend_score"] = downtrend_score
        return work

    pivots["index"] = pd.to_datetime(pivots["index"])

    current_growth_id = 0
    current_down_id = 0

    for i in range(len(pivots) - 1):
        p1 = pivots.iloc[i]
        p2 = pivots.iloc[i + 1]

        start_ts = p1["index"]
        end_ts = p2["index"]
        mask = (work.index >= start_ts) & (work.index <= end_ts)
        idx_slice = work.index[mask]

        if len(idx_slice) < min_len:
            continue

        # determine direction
        if p1["type"] == "Trough" and p2["type"] == "Peak":
            leg_type = "up"
        elif p1["type"] == "Peak" and p2["type"] == "Trough":
            leg_type = "down"
        else:
            continue

        length = len(idx_slice)
        scores = _apply_decay(length, floor=decay_floor, mode=decay_mode)

        if leg_type == "up":
            current_growth_id += 1
            is_growth.loc[idx_slice] = 1
            growth_id.loc[idx_slice] = current_growth_id
            growth_pos.loc[idx_slice] = np.arange(length)
            growth_score.loc[idx_slice] = scores
        else:
            current_down_id += 1
            is_downtrend.loc[idx_slice] = 1
            downtrend_id.loc[idx_slice] = current_down_id
            downtrend_pos.loc[idx_slice] = np.arange(length)
            downtrend_score.loc[idx_slice] = scores

            if label_down_legs:
                # optional legacy behavior: reuse growth columns for down legs
                current_growth_id += 1
                is_growth.loc[idx_slice] = 1
                growth_id.loc[idx_slice] = current_growth_id
                growth_pos.loc[idx_slice] = np.arange(length)
                growth_score.loc[idx_slice] = scores

    work["is_growth"] = is_growth
    work["growth_id"] = growth_id
    work["growth_pos"] = growth_pos
    work["growth_score"] = growth_score
    work["is_downtrend"] = is_downtrend
    work["downtrend_id"] = downtrend_id
    work["downtrend_pos"] = downtrend_pos
    work["downtrend_score"] = downtrend_score

    return work
