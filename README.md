# Crop yield estimates for a farmers' group

Cleans the plot records of seasons 2023 to 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean plots to `data/processed/plots.csv`, the bad ones with a reason to `data/processed/rejected_plots.csv` and the counts to `reports/data_quality.json`.
