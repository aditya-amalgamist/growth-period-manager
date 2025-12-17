# growth_labeling/visualisation.py

import matplotlib.pyplot as plt
import pandas as pd

# def plot_price_with_growth(
#     df: pd.DataFrame,
#     price_col: str = "Close",
#     growth_col: str = "is_growth",
#     growth_score_col: str = "growth_score",
#     figsize=(14, 6),
#     title="Price with Growth Periods",
#     save_plot = True
# ):
#     """
#     Plots price and shades growth periods.
#     If growth_score exists, we’ll modulate alpha by score (nice for decay).
#     """
#     data = df.copy().dropna(subset=[price_col])
#     data = data.sort_index()

#     fig, ax = plt.subplots(figsize=figsize)

#     # 1) plot price
#     ax.plot(data.index, data[price_col], label=price_col, linewidth=1.4)

#     # 2) shade growth zones
#     in_growth = False
#     start_ts = None

#     for ts, row in data.iterrows():
#         is_g = bool(row.get(growth_col, 0))
#         if is_g and not in_growth:
#             # start of growth zone
#             in_growth = True
#             start_ts = ts
#         elif (not is_g) and in_growth:
#             # end of growth zone
#             end_ts = ts
#             ax.axvspan(start_ts, end_ts, color="green", alpha=0.12)
#             in_growth = False

#     # if it ended in growth
#     if in_growth:
#         ax.axvspan(start_ts, data.index[-1], color="green", alpha=0.12)

#     ax.set_title(title)
#     ax.set_xlabel("Time")
#     ax.set_ylabel("Price")
#     ax.legend()
#     ax.grid(alpha=0.3)
#     plt.tight_layout()
#     plt.show()
#     return fig, ax


# def plot_price_and_score(
#     df: pd.DataFrame,
#     price_col: str = "Close",
#     score_col: str = "growth_score",
#     figsize=(14, 6),
#     title="Price and Growth Score",
# ):
#     """
#     Two-axis plot: price + growth_score to see alignment in time.
#     """
#     data = df.copy().sort_index()

#     fig, ax1 = plt.subplots(figsize=figsize)

#     ax1.plot(data.index, data[price_col], label=price_col, linewidth=1.3)
#     ax1.set_ylabel("Price")
#     ax1.grid(alpha=0.3)

#     ax2 = ax1.twinx()
#     ax2.plot(
#         data.index,
#         data[score_col],
#         label=score_col,
#         linewidth=1.0,
#         linestyle="--",
#     )
#     ax2.set_ylabel("Growth Score (0-1)")

#     lines, labels = ax1.get_legend_handles_labels()
#     lines2, labels2 = ax2.get_legend_handles_labels()
#     ax1.legend(lines + lines2, labels + labels2, loc="upper left")

#     ax1.set_title(title)
#     plt.tight_layout()
#     plt.show()
#     return fig, ax1, ax2


import os
import matplotlib.pyplot as plt
import pandas as pd

def plot_price_with_growth(
    df: pd.DataFrame,
    stock:str,
    price_col: str = "Close",
    growth_col: str = "is_growth",
    growth_score_col: str = "growth_score",
    figsize=(14, 6),
    title="Price with Growth Periods",
    save_plot: bool = True,
    output_dir: str = "./plots",
    show_plot: bool = False,
):
    """
    Plots price and shades growth periods.
    Optionally saves the figure to disk.
    """
    data = df.copy().dropna(subset=[price_col])
    data = data.sort_index()

    fig, ax = plt.subplots(figsize=figsize)

    # 1) Plot price
    ax.plot(data.index, data[price_col], label=price_col, linewidth=1.4)

    # 2) Shade growth zones
    in_growth = False
    start_ts = None

    for ts, row in data.iterrows():
        is_g = bool(row.get(growth_col, 0))
        if is_g and not in_growth:
            in_growth = True
            start_ts = ts
        elif (not is_g) and in_growth:
            end_ts = ts
            ax.axvspan(start_ts, end_ts, color="green", alpha=0.12)
            in_growth = False

    if in_growth:
        ax.axvspan(start_ts, data.index[-1], color="green", alpha=0.12)

    ax.set_title(f'{stock}_{title}')
    ax.set_xlabel("Time")
    ax.set_ylabel("Price")
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()

    # Save plot
    if save_plot:
        filename = f"{stock}_price_with_growth.png"
        os.makedirs(output_dir, exist_ok=True)
        save_path = os.path.join(output_dir, filename)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return fig, ax


def plot_price_and_score(
    df: pd.DataFrame,
    stock:str,
    price_col: str = "Close",
    score_col: str = "growth_score",
    down_score_col: str = "downtrend_score",
    figsize=(14, 6),
    title="Price and Growth Score",
    save_plot: bool = True,
    output_dir: str = "./plots",
    show_plot: bool = False,
):
    """
    Two-axis plot: price + scoring curves (growth and optional downtrend) to see alignment in time.
    Optionally saves the figure to disk.
    """
    data = df.copy().sort_index()

    fig, ax1 = plt.subplots(figsize=figsize)

    ax1.plot(data.index, data[price_col], label=price_col, linewidth=1.3)
    ax1.set_ylabel("Price")
    ax1.grid(alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(
        data.index,
        data[score_col],
        label=score_col,
        linewidth=1.0,
        linestyle="--",
        color="orange",
    )

    if down_score_col in data.columns:
        ax2.plot(
            data.index,
            data[down_score_col],
            label=down_score_col,
            linewidth=1.0,
            linestyle=":",
            color="red",
        )

    ax2.set_ylabel("Growth/Downtrend Score (0-1)")

    lines, labels = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines + lines2, labels + labels2, loc="upper left")

    ax1.set_title(f'{stock}_{title}')
    plt.tight_layout()

    # Save plot
    if save_plot:
        os.makedirs(output_dir, exist_ok=True)
        filename = f"{stock}_price_and_growth_score.png"
        save_path = os.path.join(output_dir, filename)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"Plot saved to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return fig, ax1, ax2
