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



## Data sources and attribution

This project uses and adapts publicly available datasets from the following sources:

- Smart Grid Smart City (SGSC) data: Roberts, Mike; Haghdadi, Navid; Bruce, Anna; MacGill, Iain (2019), “Clustered residential electricity load profiles from Smart Grid Smart City dataset”, Mendeley Data, V1, doi: 10.17632/zm4f727vvr.1
  - License: Creative Commons Attribution 4.0 International (CC BY 4.0)
  - Source: [Mendeley Data](https://data.mendeley.com/datasets/zm4f727vvr/1)

- AEMO price and demand data: historical 30-minute interval regional reference prices and total demand for the NSW region from the Australian Energy Market Operator (AEMO).