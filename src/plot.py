import calendar
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CLEANED_DATA_DIR = DATA_DIR / "cleaned"
INPUT_PATH = CLEANED_DATA_DIR / "sgsc_cleaned.csv"
OUTPUT_PATH = CLEANED_DATA_DIR / "fig.png"

COLORS = {"House": "#d94f83", "Apartment": "#3986b7"}


def plot_average_consumption():
    """Create and save hourly and monthly average-consumption charts."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Cleaned SGSC data not found: {INPUT_PATH}")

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

    dwelling_labels = {1: "House", 0: "Apartment"}
    data["DWELLING_TYPE"] = data["DWELLING_TYPE"].map(dwelling_labels)
    data = data.dropna(subset=["DWELLING_TYPE"])
    if data.empty:
        raise ValueError("No rows have a recognized DWELLING_TYPE value (1=House, 0=Unit).")

    timestamps = data["DATETIME_30MIN"]
    data["HOUR"] = timestamps.dt.hour
    data["IS_WEEKEND"] = timestamps.dt.dayofweek >= 5
    data["MONTH"] = timestamps.dt.month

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

    data["DATE"] = timestamps.dt.date
    daily_totals = (
        data.groupby(["CUSTOMER_ID", "DATE", "MONTH"], as_index=False)["KWH_READING"]
        .sum()
    )
    monthly_average = daily_totals.groupby("MONTH")["KWH_READING"].mean().reindex(range(1, 13))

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
    month_axis.plot(
        monthly_average.index,
        monthly_average.values,
        color="#66558f",
        marker="o",
        markersize=5,
        linewidth=2.5,
        zorder=2,
    )
    month_axis.set_title("(b) Average daily use by month", loc="left", pad=12)
    month_axis.set_xlabel("Month")
    month_axis.set_ylabel("Mean daily use per customer (kWh)")
    month_axis.set_xticks(range(1, 13), [calendar.month_abbr[m] for m in range(1, 13)])
    month_axis.set_xlim(0.7, 12.3)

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


if __name__ == "__main__":
    plot_average_consumption()