import numpy as np
import pandas as pd
import pytest

from src.train_model import add_rain_sq, cross_validate, mae, make_model


def plots(n=60):
    """Yield is a hill over rain: best at 1000 mm, so only the curve can learn it."""
    rain = np.linspace(600, 1400, n)
    return add_rain_sq(pd.DataFrame({'rain_mm': rain, 'fertiliser_kg': 50, 'seed_type': 'Local', 'soil': 'Loam',
                                     'watered': ['Yes', 'No'] * (n // 2), 'yield_qtl': 25 - ((rain - 1000) / 100) ** 2}))


def test_rain_sq_is_the_square_of_rain_in_100_mm():
    assert add_rain_sq(pd.DataFrame({'rain_mm': [1100]}))['rain_sq'].iloc[0] == pytest.approx(121)


def test_ac1_ac3_the_curve_wins_and_scores_repeat():
    rows = plots()
    assert cross_validate(rows, 'V2') < 0.01 < cross_validate(rows, 'V1')
    assert cross_validate(rows, 'V1') == cross_validate(rows, 'V1')


def test_ac2_average_error_counts_up_and_down():
    assert mae(pd.Series([18.0, 23.0]), pd.Series([22.0, 22.0])) == 2.5


def test_an_unseen_soil_does_not_stop_the_model():
    rows = plots()
    assert len(make_model('V2').fit(rows, rows['yield_qtl']).predict(rows.assign(soil='New'))) == len(rows)
