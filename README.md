# Forecasting Household Electricity Use for Unseen Homes

A machine learning pipeline that forecasts half-hourly residential electricity consumption for households with no prior training history, evaluated across short and medium term lead times (1 hour, 3 days, and 1 week ahead).

## Overview

This project investigates the "cross-household generalisation gap", determining whether gradient-boosted decision trees trained on historical smart-meter data can accurately forecast demand for entirely unseen households using only recent consumption readings and calendar features.

## Key Features & Methodology

- **Multi-Horizon Forecasting:** Predicts half-hourly energy demand at 1-hour, 3-day, and 1-week lead times.
- **Models:** Implements and tunes **LightGBM** and **XGBoost** models, benchmarking them against a simple persistence baseline.
- **Dataset:** Processes 2013 smart-meter data from Australian households (Smart Grid, Smart City trial), splitting data by household ID.
- **Decision Analysis:** Translates forecasts into practical use cases, including evening peak load-shifting alerts and weekly cost budgeting under real time-of-use tariffs.

## Results

- **Accuracy:** Outperformed simple historical baselines by 19% (1 hour), 23% (3 days), and 19.5% (1 week) in mean absolute error across unseen test households.
- **Robustness:** Achieved superior accuracy on 28 out of 30 previously unseen test households.
- **Insights:** Demonstrated strong capability in predicting demand timing and peak structure, while identifying challenges in magnitude estimation and budgeting for steady baseline households.

See `Report.pdf` for a formal write up.

## Data preparation

To download the dataset used for model training, see `DATA_PREP.md` for detailed instructions.

The preparation uses Python 3 and depends on the following packages:

- pandas
- numpy
- requests

```bash
pip install pandas numpy requests
```

#### Script summary

- `src/fetch_aemo.py`: downloads raw AEMO market datasets for a selected year and region.
- `src/clean_aemo.py`: cleans the raw AEMO CSV into a compact, analysis-ready table.
- `src/clean_sgsc.py`: converts SGSC wide-form interval data into long-form per-customer readings.
- `src/unify.py`: merges both sources, engineers features, and creates train/validation/test output files.

Additional info is provided in each file.

## Modelling

The modelling pipeline in [`oscar_modelling/`](oscar_modelling/) uses LightGBM and XGBoost to forecast half-hourly household electricity consumption at lead times of **1 hour, 3 days and 1 week**. Both models are compared with a simple baseline that repeats the reading from the same lead time earlier. Training, tuning and testing use separate household groups, with MAE and RMSE averaged equally across households. See the [modelling README](oscar_modelling/README.md) for setup, running instructions and output details.

## Data sources and attribution

This project uses and adapts publicly available datasets from the following sources:

- Smart Grid Smart City (SGSC) data: Roberts, Mike; Haghdadi, Navid; Bruce, Anna; MacGill, Iain (2019), “Clustered residential electricity load profiles from Smart Grid Smart City dataset”, Mendeley Data, V1, doi: 10.17632/zm4f727vvr.1
  - License: Creative Commons Attribution 4.0 International (CC BY 4.0)
  - Source: [Mendeley Data](https://data.mendeley.com/datasets/zm4f727vvr/1)

- AEMO price and demand data: historical 30-minute interval regional reference prices and total demand for the NSW region from the Australian Energy Market Operator (AEMO).
