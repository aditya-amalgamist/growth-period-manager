# growth_labeling/growth_label_manager.py

import pandas as pd
import time
from config import DEFAULT_GROWTH_CONFIG
from add_indicators import add_base_indicators
from create_growth_periods import create_growth_labels
from evaluation import basic_stats, period_quality, feature_alignment
from config import config
from load_master_data import load_master_stock_data
from visualisation import *
from zigzag_growth import label_from_zigzag
def run_growth_label_pipeline(
    ohlcv: pd.DataFrame,
    config: dict = None,
    eval_mode: bool = True,
):
    """
    High-level manager.
    1. add indicators
    2. create growth labels
    3. (optional) run evaluation reports
    Returns:
        labeled_df, reports_dict
    """
    if config is None:
        config = DEFAULT_GROWTH_CONFIG.copy()
    else:
        # shallow merge
        c = DEFAULT_GROWTH_CONFIG.copy()
        c.update(config)
        config = c

    # 1) indicators
    work = add_base_indicators(
        ohlcv,
        ema_fast=config["ema_fast"],
        ema_slow=config["ema_slow"],
        atr_len=config["atr_len"],
        persistence_window=config["persistence_window"],
    )

    # 2) growth labels
    labeled = create_growth_labels(work, config)

    reports = {}
    if eval_mode:
        reports["basic_stats"] = basic_stats(labeled)
        reports["period_quality"] = period_quality(
            labeled, horizon=config["forward_horizon"]
        )
        reports["feature_alignment"] = feature_alignment(
            labeled,
            features=[
                "ema_fast_slope",
                "persistence_n",
                "atr_pct",
                "ema_fast",
                "ema_slow",
            ],
        )

    return labeled, reports


if __name__ == "__main__":
    base_candle = config["base_candle"]
    # stocks = ["TCS","MAZDOCK","RELIANCE","SBIN","HINDALCO","AUBANK"]
    stocks = ["SBIN"]

    for st in stocks:
        config["stock_name"] = st
        t0 = time.time()
        stock_df_dict = load_master_stock_data(
            short_candle=base_candle,
            long_candle=config["long_candle"],
            stock_list=[config["stock_name"]],
            config=config
        )
        print(f"TIME_LOG load_master_stock_data took {time.time() - t0:.2f} seconds")

        stock_df = stock_df_dict[config["stock_name"]][base_candle].copy()
        zigzag_labeled = label_from_zigzag(stock_df, price_col="Close", threshold=0.05,smoothing_period=8)
        print(zigzag_labeled.columns)
        reports = {
            "basic_stats": basic_stats(zigzag_labeled),
            "period_quality": period_quality(zigzag_labeled, horizon=8),
        }
        

        # lab,rep = run_growth_label_pipeline(stock_df, eval_mode=True)
        print(reports)
        # with open('output/dialy_gp_metrics.txt','a') as f:
        #     f.write(f"Stock: {st}\n")
        #     # f.write(f"ZigZag Growth Period Metrics:\n")
        #     f.write(f"{reports}\n\n")
        #     f.write(f"===================REPORT END====================\n\n")

        # plot_price_with_growth(zigzag_labeled,stock=st)

        plot_price_and_score(zigzag_labeled,stock=st)
