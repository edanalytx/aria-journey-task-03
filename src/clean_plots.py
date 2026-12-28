"""Clean the plot records and add soil, rain and yield per acre."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
MAX_YIELD = 60


def reasons(plots, villages):
    """One reason for each plot. The first problem in this order counts: village, area, harvest."""
    area, harvest = plots['area_acre'], plots['harvest_qtl']
    problems = [~plots['village_code'].isin(villages['village_code']), ~(area > 0),
                ~((harvest > 0) & (harvest <= MAX_YIELD * area))]
    return pd.Series(np.select(problems, ['unknown_village', 'bad_area', 'bad_harvest'], default=''), index=plots.index)


def build(plots, villages, rain):
    once = plots.drop_duplicates('plot_id')
    reason = reasons(once, villages)
    rejected = once[reason != ''].assign(reason=reason[reason != ''])
    clean = once[reason == ''].merge(villages, on='village_code', how='left', validate='many_to_one')
    clean = clean.merge(rain, on=['village_code', 'season'], how='left', validate='many_to_one')
    clean['yield_qtl'] = (clean['harvest_qtl'] / clean['area_acre']).round(2)
    counts = {'plots_read': len(plots), 'repeats_removed': len(plots) - len(once), 'rejected': len(rejected),
              'kept': len(clean)}
    return clean, rejected, counts


def main():
    clean, rejected, counts = build(*(pd.read_csv(RAW / f'{f}.csv') for f in ('plots', 'villages', 'rain')))
    OUT.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT / 'plots.csv', index=False)
    rejected.to_csv(OUT / 'rejected_plots.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(counts, rejected['reason'].value_counts().to_dict(), 'blank rain:', int(clean['rain_mm'].isna().sum()))


if __name__ == '__main__':
    main()
