# Crop yield estimates for a farmers' group

Cleans the plot records of seasons 2023 to 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean plots to `data/processed/plots.csv`, the bad ones with a reason to `data/processed/rejected_plots.csv` and the counts to `reports/data_quality.json`.

## Data dictionary

`data/processed/plots.csv`: one row for each plot and season.

| Column | Meaning | Unit |
| --- | --- | --- |
| `plot_id` | Number of the plot record | Code, like F00001 |
| `season` | Year of the harvest | Year |
| `village_code` | Code of the village | Code, like V17 |
| `seed_type` | Seed used: Local or Improved | Name |
| `watered` | The plot has its own water supply | Yes or No |
| `fertiliser_kg` | Fertiliser used for one acre | kg per acre |
| `area_acre` | Size of the plot | acre |
| `harvest_qtl` | Paddy harvested from the plot | quintal (100 kg) |
| `village` | Name of the village, from `villages.csv` | Name |
| `soil` | Soil of the village, from `villages.csv` | Name |
| `rain_mm` | Rain in that village in that season, from `rain.csv` | mm |
| `yield_qtl` | Harvest divided by area | quintal per acre |

`make baseline` splits the plots by season and writes a simple yield rule and its error to `reports/yield/`.

`make train` compares two linear regressions on the training plots and scores the better one once on the plots of 2025.

## How to rebuild

`make data baseline train` rebuilds every table and both charts from `data/raw/`. The plan is in `reports/harvest_plan.md`.
