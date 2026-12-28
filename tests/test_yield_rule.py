"""One test for each point, on 7 plots worked out by hand."""
from pathlib import Path

import pandas as pd

from src.yield_rule import rule_error, split, summary, usual_yield

PLOTS = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean_plots.csv')
TRAIN, TEST = split(PLOTS)
USUAL = usual_yield(TRAIN)
ERROR = rule_error(TEST, USUAL)


def test_ac1_split_by_season_with_nothing_lost():
    assert set(TRAIN['season']) == {2023, 2024} and set(TEST['season']) == {2025}
    assert sorted([*TRAIN['plot_id'], *TEST['plot_id']]) == sorted(PLOTS['plot_id'])


def test_ac2_average_of_the_training_plots_only():
    row = USUAL.set_index(['seed_type', 'watered']).loc[('Improved', 'Yes')]
    assert (row['plots'], row['avg_yield_qtl']) == (3, 22.00)


def test_ac3_errors_up_and_down_do_not_cancel():
    row = ERROR.set_index('seed_type').loc['Improved']
    assert (row['plots'], row['mae_qtl']) == (2, 2.50)


def test_ac4_summary_has_gain_error_and_rain():
    text = summary(USUAL, ERROR, PLOTS.groupby('season')['rain_mm'].mean())
    assert '12.00 more' in text and '2.50' in text and '1.00' in text and '150 mm less' in text
