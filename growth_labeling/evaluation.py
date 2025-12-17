# growth_labeling/evaluation.py

import pandas as pd
import numpy as np

def basic_stats(df: pd.DataFrame) -> dict:
    total_bars = len(df)
    growth_bars = int(df["is_growth"].sum())
    growth_pct = growth_bars / total_bars if total_bars else 0.0
    n_periods = df["growth_id"].nunique(dropna=True)

    return {
        "total_bars": total_bars,
        "growth_bars": growth_bars,
        "growth_pct": growth_pct,
        "n_periods": n_periods,
    }


def period_quality(df: pd.DataFrame, horizon: int = 8) -> pd.DataFrame:
    """
    Returns per-period metrics so we can inspect distribution.
    """
    out = []
    for gid, gdf in df.groupby("growth_id", dropna=True):
        gdf = gdf.sort_index()
        start_ts = gdf.index[0]
        start_close = gdf["Close"].iloc[0]

        # forward return over horizon (bounded by df end)
        all_df = df.sort_index()
        start_loc = all_df.index.get_loc(start_ts)
        target_loc = min(len(all_df) - 1, start_loc + horizon)
        fwd_close = all_df["Close"].iloc[target_loc]
        fwd_ret = (fwd_close / start_close) - 1.0

        avg_persist = gdf["persistence_n"].mean()
        avg_slope = gdf["ema_fast_slope"].mean()
        max_atr_pct = gdf["atr_pct"].max()
        length = len(gdf)

        out.append(
            {
                "growth_id": gid,
                "start_ts": start_ts,
                "length": length,
                "fwd_ret_h": fwd_ret,
                "avg_persistence": avg_persist,
                "avg_ema_slope": avg_slope,
                "max_atr_pct": max_atr_pct,
            }
        )

    return pd.DataFrame(out)


def feature_alignment(df: pd.DataFrame, features=None) -> pd.DataFrame:
    if features is None:
        features = ["ema_fast_slope", "persistence_n", "atr_pct"]

    rows = []
    for feat in features:
        if feat not in df.columns:
            continue
        corr = df[["growth_score", feat]].dropna().corr().iloc[0, 1]
        rows.append({"feature": feat, "corr_with_growth_score": corr})

    return pd.DataFrame(rows)


def export_growth_starts(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handy for Bucket 3 training: list of (timestamp, growth_id)
    """
    starts = df.dropna(subset=["growth_id"]).copy()
    starts = starts.sort_values(["growth_id", "growth_pos"])
    starts = starts[starts["growth_pos"] == 0]
    return starts[["growth_id", "Close"]].rename(columns={"Close": "start_close"})
