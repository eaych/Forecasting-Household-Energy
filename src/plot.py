import calendar
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CLEANED_DATA_DIR = DATA_DIR / "cleaned"
INPUT_PATH = CLEANED_DATA_DIR / "sgsc_cleaned.csv"
OUTPUT_PATH = CLEANED_DATA_DIR / "fig2.png"
PIPELINE_OUTPUT_PATH = CLEANED_DATA_DIR / "fig3.png"

COLORS = {"House": "#d94f83", "Apartment": "#3986b7"}

def plot_average_consumption():
    """Create and save hourly and monthly average-consumption charts."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Cleaned SGSC data not found: {INPUT_PATH}")

    print("reading file...")
    data = pd.read_csv(INPUT_PATH, parse_dates=["DATETIME_30MIN"])
    required_columns = {
        "DATETIME_30MIN",
        "KWH_READING",
        "CUSTOMER_ID",
        "DWELLING_TYPE",
    }
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Input CSV is missing required columns: {missing}")

    data = data.dropna(
        subset=["DATETIME_30MIN", "KWH_READING", "CUSTOMER_ID", "DWELLING_TYPE"]
    ).copy()
    if data.empty:
        raise ValueError("Input CSV has no valid timestamp and consumption readings.")

    print("labelling household type...")
    dwelling_labels = {1: "House", 0: "Apartment"}
    data["DWELLING_TYPE"] = data["DWELLING_TYPE"].map(dwelling_labels)
    data = data.dropna(subset=["DWELLING_TYPE"])
    if data.empty:
        raise ValueError("No rows have a recognized DWELLING_TYPE value (1=House, 0=Unit).")

    print("timestamping...")
    timestamps = data["DATETIME_30MIN"]
    data["HOUR"] = timestamps.dt.hour
    data["IS_WEEKEND"] = timestamps.dt.dayofweek >= 5
    data["MONTH"] = timestamps.dt.month

    print("getting hourly average...")
    hourly_average = (
        data.groupby(["DWELLING_TYPE", "IS_WEEKEND", "HOUR"])["KWH_READING"]
        .mean()
        .reindex(
            pd.MultiIndex.from_product(
                [dwelling_labels.values(), [False, True], range(24)],
                names=["DWELLING_TYPE", "IS_WEEKEND", "HOUR"],
            )
        )
        .sort_index()
    )
    print("getting dates...")
    data["DATE"] = timestamps.dt.date
    daily_totals = (
        data.groupby(
            ["CUSTOMER_ID", "DWELLING_TYPE", "DATE", "MONTH"], as_index=False
        )["KWH_READING"]
        .sum()
    )
    monthly_average = (
        daily_totals.groupby(["DWELLING_TYPE", "MONTH"])["KWH_READING"]
        .mean()
        .unstack("DWELLING_TYPE")
        .reindex(range(1, 13), axis=0)
    )
    monthly_average["Overall average"] = monthly_average[["House", "Apartment"]].mean(axis=1)

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.color": "#454545",
            "ytick.color": "#454545",
        }
    )
    figure, (hour_axis, month_axis) = plt.subplots(
        1,
        2,
        figsize=(13, 5.2),
        gridspec_kw={"width_ratios": [1.25, 0.9]},
    )

    print("plotting...")
    for dwelling_type in ("House", "Apartment"):
        for is_weekend, day_label, line_style in (
            (False, "Weekday", "-"),
            (True, "Weekend", "--"),
        ):
            values = hourly_average.loc[(dwelling_type, is_weekend)]
            hour_axis.plot(
                values.index,
                values.values,
                color=COLORS[dwelling_type],
                linestyle=line_style,
                linewidth=2.2,
                label=f"{dwelling_type} · {day_label}",
            )

    hour_axis.set_title("(a) Average use throughout the day", loc="left", pad=12)
    hour_axis.set_xlabel("Hour of day")
    hour_axis.set_ylabel("Mean use per half-hour (kWh)")
    hour_axis.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 23])
    hour_axis.set_xlim(0, 23)
    hour_axis.legend(frameon=False, ncol=2, loc="upper left", fontsize=9)

    month_axis.axvspan(5.5, 8.5, color="#eef0f4", zorder=0)
    for dwelling_type in ("House", "Apartment"):
        month_axis.plot(
            monthly_average.index,
            monthly_average[dwelling_type],
            color=COLORS[dwelling_type],
            marker="o",
            markersize=5,
            linewidth=2.5,
            label=dwelling_type,
            zorder=2,
        )
    month_axis.plot(
        monthly_average.index,
        monthly_average["Overall average"],
        color="#3d9254",
        marker="o",
        markersize=5,
        linewidth=2.7,
        label="Average",
        zorder=3,
    )
    month_axis.set_title("(b) Average daily use by month and household type", loc="left", pad=12)
    month_axis.set_xlabel("Month")
    month_axis.set_ylabel("Mean daily use per customer (kWh)")
    month_axis.set_xticks(range(1, 13), [calendar.month_abbr[m] for m in range(1, 13)])
    month_axis.set_xlim(0.7, 12.3)
    month_axis.legend(frameon=False, loc="upper left", fontsize=9)

    for axis in (hour_axis, month_axis):
        axis.grid(axis="y", color="#dedede", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color("#777777")
        axis.spines["bottom"].set_color("#777777")

    figure.tight_layout()

    CLEANED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT_PATH, dpi=180, bbox_inches="tight", facecolor="white")
    print(f"Average consumption charts saved to {OUTPUT_PATH}")
    plt.close(figure)

def gen_forecast_pipeline():
    """Draw and save the forecasting workflow from raw data to final evaluation."""
    figure, axis = plt.subplots(figsize=(16, 8))
    axis.set_xlim(0, 17)
    axis.set_ylim(0, 8)
    axis.axis("off")

    colors = {
        "data": "#e8eef5",
        "process": "#e6f2ef",
        "development": "#f8edf2",
        "test": "#fff1df",
        "final": "#e8f1e7",
        "edge": "#52616b",
        "text": "#263238",
    }

    def add_box(x, y, width, height, heading, detail, fill):
        box = FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.08,rounding_size=0.12",
            linewidth=1.2,
            edgecolor=colors["edge"],
            facecolor=colors[fill],
        )
        axis.add_patch(box)
        axis.text(
            x + width / 2,
            y + height * 0.67,
            heading,
            ha="center",
            va="center",
            fontsize=10,
            fontweight="bold",
            color=colors["text"],
            wrap=True,
        )
        axis.text(
            x + width / 2,
            y + height * 0.30,
            detail,
            ha="center",
            va="center",
            fontsize=8.5,
            color=colors["text"],
            wrap=True,
        )

    def add_arrow(start, end, label=None, label_offset=(0, 0)):
        axis.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={"arrowstyle": "-|>", "color": colors["edge"], "lw": 1.5},
        )
        if label:
            axis.text(
                (start[0] + end[0]) / 2 + label_offset[0],
                (start[1] + end[1]) / 2 + label_offset[1],
                label,
                ha="center",
                va="center",
                fontsize=8,
                color=colors["edge"],
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
            )

    axis.text(
        0.35,
        7.55,
        "Figure 3. Forecasting pipeline",
        fontsize=17,
        fontweight="bold",
        color=colors["text"],
        ha="left",
    )
    axis.text(
        0.35,
        7.15,
        "All households receive the same data preparation; the household split controls model fitting and final evaluation.",
        fontsize=10,
        color=colors["edge"],
        ha="left",
    )

    box_width, box_height = 2.15, 1.15
    add_box(0.35, 4.65, box_width, box_height, "Raw data", "AEMO market data\nSGSC household readings", "data")
    add_box(3.0, 4.65, box_width, box_height, "Clean and join", "Align timestamps\nBuild modelling table", "process")
    add_box(5.65, 4.65, box_width, box_height, "Build inputs by lead time", "Same inputs for all households\n1 hour · 3 days · 1 week", "process")
    add_box(8.3, 4.65, box_width, box_height, "Household split", "Group by customer ID\nNo household overlap", "process")

    add_box(11.0, 5.6, box_width, box_height, "Development households", "Learn and tuning groups", "development")
    add_box(13.95, 5.6, box_width, box_height, "Train and tune", "Fit candidates; select\nusing tuning households", "development")
    add_box(13.95, 3.55, box_width, box_height, "Final models", "Freeze selected model\nfor each lead time", "final")

    add_box(11.0, 1.45, box_width, box_height, "Unseen test households", "Held out from training\nand tuning", "test")
    add_box(13.95, 1.45, box_width, box_height, "Single final test", "Apply frozen models once;\nreport performance", "final")

    add_arrow((2.5, 5.225), (3.0, 5.225))
    add_arrow((5.15, 5.225), (5.65, 5.225))
    add_arrow((7.8, 5.225), (8.3, 5.225))
    add_arrow((10.45, 5.42), (11.0, 6.05), "development", (0.02, 0.16))
    add_arrow((10.45, 4.95), (11.0, 2.02), "held out", (0.12, -0.02))
    add_arrow((13.15, 6.175), (13.95, 6.175))
    add_arrow((15.025, 5.6), (15.025, 4.7))
    add_arrow((13.15, 2.025), (13.95, 2.025))
    add_arrow((15.025, 3.55), (15.025, 2.6), "frozen models", (0.72, 0))

    figure.text(
        0.5,
        0.035,
        "Figure 3. The forecasting pipeline, from raw data to a single final test on unseen households.",
        ha="center",
        fontsize=9,
        color=colors["edge"],
    )
    figure.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.10)
    CLEANED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(PIPELINE_OUTPUT_PATH, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(f"Forecast pipeline diagram saved to {PIPELINE_OUTPUT_PATH}")

if __name__ == "__main__":
    # plot_average_consumption()
    gen_forecast_pipeline()