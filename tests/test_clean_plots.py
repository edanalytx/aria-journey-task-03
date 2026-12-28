"""One test for each point, on 9 plots worked out by hand."""
from pathlib import Path

import pandas as pd

from src.clean_plots import build

F = Path(__file__).parent / 'fixtures'
CLEAN, REJECTED, COUNTS = build(*(pd.read_csv(F / f'{f}.csv') for f in ('plots', 'villages', 'rain')))


def test_ac1_a_repeat_is_kept_once():
    assert (CLEAN['plot_id'] == 'P1').sum() == 1 and COUNTS['repeats_removed'] == 1


def test_ac2_bad_plots_have_a_reason():
    assert REJECTED.set_index('plot_id')['reason'].to_dict() == {
        'P2': 'unknown_village', 'P3': 'bad_area', 'P4': 'bad_area', 'P5': 'bad_harvest', 'P6': 'bad_harvest',
        'P8': 'unknown_village'}       # also has no area: the first problem counts


def test_ac3_yield_and_rain_of_the_right_season():
    row = CLEAN.set_index('plot_id').loc['P1']
    assert (row['yield_qtl'], row['rain_mm'], row['soil'], row['village']) == (18.0, 1100, 'Loam', 'Belgaon')


def test_ac3_exactly_60_per_acre_is_kept():
    assert CLEAN.set_index('plot_id').loc['P7', 'yield_qtl'] == 60.0


def test_ac4_the_counts_add_up():
    assert COUNTS['plots_read'] == COUNTS['repeats_removed'] + COUNTS['rejected'] + COUNTS['kept'] == 9
    assert COUNTS['kept'] == len(CLEAN) and COUNTS['rejected'] == len(REJECTED)
