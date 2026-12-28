"""One test for each cleaning rule, each with its own tiny file, and one count test on the real data."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.clean_plots import RAW, REPORT, build

F = Path(__file__).parent / 'fixtures'


def run(name):
    return build(pd.read_csv(F / f'rule_{name}.csv'), pd.read_csv(F / 'villages.csv'), pd.read_csv(F / 'rain.csv'))


def test_a_repeated_plot_is_kept_once():
    clean, _, counts = run('repeated')
    assert list(clean['plot_id']) == ['G1', 'G2'] and counts['repeats_removed'] == 1


def check(name):
    clean, rejected, _ = run(name)
    assert list(clean['plot_id']) == ['G1', 'G2']
    assert rejected.set_index('plot_id')['reason'].to_dict() == {'B1': name}


def test_an_unknown_village_is_rejected():
    check('unknown_village')


def test_a_bad_area_is_rejected():
    check('bad_area')


def test_a_bad_harvest_is_rejected():
    check('bad_harvest')


@pytest.mark.skipif(not REPORT.is_file(), reason='run make data first')
def test_the_real_counts_add_up_and_match_the_raw_file():
    c = json.loads(REPORT.read_text(encoding='utf-8'))
    raw = pd.read_csv(RAW / 'plots.csv')['plot_id']
    assert c['plots_read'] == c['repeats_removed'] + c['rejected'] + c['kept'], f'The counts do not add up: {c}'
    # The sum alone stays right when repeats are kept, so count the different plots in the raw file too.
    assert c['rejected'] + c['kept'] == raw.nunique(), f'{raw.nunique()} different plots in the raw file, but: {c}'
