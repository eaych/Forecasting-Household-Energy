# Oscar's modelling contribution

This folder adds the modelling program, tests, documentation and archived summary results. Existing files elsewhere in the team repository are not replaced or modified.

The same program trains LightGBM and XGBoost at three lead times: **1 hour, 3 days and 1 week**. It predicts a half-hour consumption reading in kWh. Each model is compared with the historical reading exactly that lead time before the target. Features are reconstructed by timestamp and restricted to information timestamped at or before the forecast origin. Target-time market price/demand and customer IDs are excluded from model predictors.

## Use the team's prepared CSV files

Prepare and freeze the shared data according to the repository's existing `DATA_PREP.md`. The modelling input is the three CSVs created by the team's `src/unify.py`: `data_learn.csv`, `data_finetune.csv` and `data_test.csv`. Do not regenerate their household split midway through an experiment.

Run from this folder, pointing explicitly at the shared data directory:

```bash
cd oscar_modelling
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

python run_multihorizon.py --stage tune --horizon all \
  --data-dir ../data/cleaned --output-dir multihorizon_outputs

# Inspect validation_trials.csv and selected_settings.json first.
# Run final evaluation once, after every setting is fixed.
python run_multihorizon.py --stage final --horizon all \
  --data-dir ../data/cleaned --output-dir multihorizon_outputs

python generate_table2.py
python generate_headline_results.py
python verify_saved_results.py
python -m pytest -q
```

The distance dial is `--horizon 1h`, `3d`, `1w` or `all`. Running `all` together keeps the three official comparisons in one locked test run. Tuning reads only learning/fine-tuning households. Final-test markers prevent repeating evaluation or retuning the same experiment after opening test data.

The prespecified practical cohort caps are 100 learning, 30 fine-tuning and 30 test households. Exact selected IDs, all 18 parameter trials, selected settings and runtime versions are saved in the output directory. Final models are refitted on the selected learning plus fine-tuning households. Every result and plot must be associated with that run's own settings, household cohort and source file hashes.

## Outputs and analysis

- `results.csv`: headline scores and baseline comparisons; Table 2 reads this file only.
- `predictions.csv`: long-format customer, target time, horizon, model, actual kWh and forecast kWh.
- `predictions_wide.csv`: all three forecasts on the same row for plotting.
- `per_building_metrics.csv`: per-household MAE/RMSE and supplementary metrics.
- `validation_trials.csv`, `selected_settings.json`, `cohort.csv` and `runtime_versions.json`: experiment provenance.
- `models/`: six fitted model bundles.

Macro MAE and RMSE average household errors equally. Pooled R² is supplementary and is not household-balanced. Equal weighting does not normalise away household consumption-scale differences.

`generate_run_report.py` and the full `notebooks/predictions_starter.ipynb` additionally expect a matching `customer_metadata.csv` with the published house/unit assignments, as produced by `prepare_energy_data.py`. Do not join metadata or forecasts from a different household split. The training/evaluation program itself does not require this separate metadata export. `run_analysis_starter.py` executes the bundled notebook without requiring Jupyter once its outputs and metadata-based analysis exports exist.

## Archived results and complete original delivery

`reference_results/` contains the previously completed experiment's aggregate results, settings, tuning record and starter Figure 4. It is an archive, not the output of a new run on this shared repository's latest CSV files. That experiment used locally regenerated SGSC/AEMO modelling files and a fixed split; the same public source does not guarantee identical processed files or household partitions.

The complete original delivery, including fitted models and compressed predictions, remains at [liuczorange/enggmodel](https://github.com/liuczorange/enggmodel). Large raw data, household-level prediction exports and model binaries have not been duplicated in this code contribution. This upload does not rerun the completed final test.

For an independent reproduction of the original preparation workflow, `download_energy_data.py` and `prepare_energy_data.py` are included. They write under this folder by default and do not modify the team's existing `src/` programs or shared `../data/` directory. Source imputation, timestamp alignment and same-year rather than future-year testing remain limitations documented in `docs/handover_notes.md`.

## Tests from the team repository root

```bash
python -m pytest -q oscar_modelling/tests
```

The tests cover exact-time lags across gaps, forecast availability, hand-checked metrics, equal household weighting, disjoint preparation, both model libraries, export schemas, immutable settings and final-test locks. `requirements-lock.txt` records the published experiment's exact package versions; `requirements.txt` provides compatible installation ranges.

## Sources

Data/schema workflow: Eason Chen's data preparation in this repository and [energy-building-data-processing](https://github.com/eaych/energy-building-data-processing). Public source: Roberts, Haghdadi, Bruce and MacGill (2019), *Clustered residential electricity load profiles from Smart Grid Smart City dataset*, [DOI 10.17632/zm4f727vvr.1](https://doi.org/10.17632/zm4f727vvr.1), CC BY 4.0, together with AEMO NSW historical price/demand records. The repository's existing licence and attribution files remain unchanged.
