"""Turn the model into a plan for 2026: harvest and range for each plot, trucks and two charts."""
import math

import joblib
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from src.clean_plots import RAW
from src.train_model import MODEL, add_rain_sq
from src.yield_rule import OUT

CHARTS = OUT.parent / 'charts'
TRUCK_QTL = 90
COLUMNS = ['plot_id', 'area_acre', 'yield_estimate', 'harvest_estimate', 'low_qtl', 'high_qtl']


def add_facts(plots, villages, rain):
    rows = plots.merge(villages, on='village_code', how='left', validate='many_to_one')
    rows = rows.merge(rain, on=['village_code', 'season'], how='left', validate='many_to_one')
    missing = rows[rows[['soil', 'rain_mm']].isna().any(axis=1)]
    if len(missing):
        raise ValueError(f"No soil or rain for {list(missing['plot_id'])}")
    return rows


def harvest(rows, error):
    area, guess = rows['area_acre'], rows['yield_estimate']
    return rows.assign(harvest_estimate=(guess * area).round(1), low_qtl=((guess - error) * area).round(1),
                       high_qtl=((guess + error) * area).round(1))


def trucks(total):
    return math.ceil(total / TRUCK_QTL)


def charts(predictions, rows):
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(predictions['yield_qtl'], predictions['predicted_qtl'], s=10, alpha=0.5)
    ends = [predictions[['yield_qtl', 'predicted_qtl']].min().min(), predictions[['yield_qtl', 'predicted_qtl']].max().max()]
    ax.plot(ends, ends, color='grey', linestyle='--', label='Real = estimate')
    ax.set(title='Most estimates for 2025 are close to the real yield', xlabel='Real yield (quintals per acre)',
           ylabel='Estimated yield (quintals per acre)')
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / 'real_and_estimate.png', dpi=120)
    plt.close(fig)
    village = rows.groupby('village')['harvest_estimate'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar_label(ax.barh(village.index, village), fmt='%.0f')
    ax.set(title=f'{village.index[-1]} needs the most trucks in 2026', xlabel='Estimated harvest (quintals)')
    fig.tight_layout()
    fig.savefig(CHARTS / 'harvest_by_village.png', dpi=120)
    plt.close(fig)


def main():
    rows = add_facts(*(pd.read_csv(RAW / f'{f}.csv') for f in ('next_season', 'villages', 'rain')))
    rows['yield_estimate'] = joblib.load(MODEL).predict(add_rain_sq(rows)).round(2)
    scores = pd.read_csv(OUT / 'model_scores.csv').set_index('name')['mae_qtl']
    rows = harvest(rows, scores['model'])
    total = round(rows['harvest_estimate'].sum(), 1)
    rows[COLUMNS].to_csv(OUT / 'harvest_list.csv', index=False)
    pd.DataFrame([{'harvest_estimate': total, 'trucks': trucks(total)}]).to_csv(OUT / 'trucks.csv', index=False)
    charts(pd.read_csv(OUT / 'predictions.csv'), rows)
    print(len(rows), total, trucks(total), round(rows['low_qtl'].sum(), 1), round(rows['high_qtl'].sum(), 1), scores.to_dict())
    print(rows.groupby('village')['harvest_estimate'].sum().sort_values().tail(3).round(1).to_dict(), rows['rain_mm'].describe().round().to_dict())


if __name__ == '__main__':
    main()
