from pathlib import Path

import pandas as pd
import pytest

from src.harvest_plan import add_facts, harvest, trucks

F = Path(__file__).parent / 'fixtures'


def test_ac1_soil_and_rain_of_2026_and_estimate_inside_the_range():
    plots, villages = pd.read_csv(F / 'next_season.csv'), pd.read_csv(F / 'villages.csv')
    rain = pd.DataFrame({'village_code': ['V1', 'V1'], 'season': [2025, 2026], 'rain_mm': [900, 1200]})
    rows = add_facts(plots, villages, rain)
    assert (rows.loc[0, 'soil'], rows.loc[0, 'rain_mm']) == ('Loam', 1200)
    row = harvest(rows.assign(yield_estimate=20.0), 1.2).iloc[0]
    assert row['low_qtl'] < row['harvest_estimate'] < row['high_qtl']
    with pytest.raises(ValueError):
        add_facts(plots, villages, rain[rain['season'] == 2025])


def test_ac2_harvest_range_and_trucks():
    row = harvest(pd.DataFrame({'area_acre': [2.5], 'yield_estimate': [20.0]}), 1.2).iloc[0]
    assert (row['harvest_estimate'], row['low_qtl'], row['high_qtl']) == (50.0, 47.0, 53.0)
    assert trucks(1000) == 12 and trucks(900) == 10
