"""Compare two linear regressions on the training plots, then use the better one once on the plots of 2025."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from src.yield_rule import DATA, GROUP, OUT

MODEL = Path('models/yield_model.joblib')
WORDS = ['seed_type', 'watered', 'soil']
NUMBERS = {'V1': ['rain_mm', 'fertiliser_kg'], 'V2': ['rain_mm', 'fertiliser_kg', 'rain_sq']}


def add_rain_sq(plots):
    return plots.assign(rain_sq=(plots['rain_mm'] / 100) ** 2)


def make_model(version):
    columns = ColumnTransformer([('words', OneHotEncoder(handle_unknown='ignore'), WORDS),
                                 ('numbers', 'passthrough', NUMBERS[version])])
    return make_pipeline(columns, LinearRegression())


def mae(real, guess):
    return round((real - guess).abs().mean(), 2)


def cross_validate(train, version):
    parts = KFold(5, shuffle=True, random_state=1)
    return mae(train['yield_qtl'], pd.Series(cross_val_predict(make_model(version), train, train['yield_qtl'], cv=parts),
                                             index=train.index))


def main():
    train, test = (add_rain_sq(pd.read_csv(DATA / f'{f}.csv')) for f in ('train', 'test'))
    cv = pd.DataFrame({'version': ['V1', 'V2']})
    cv['cv_mae_qtl'] = [cross_validate(train, v) for v in cv['version']]
    best = cv.loc[cv['cv_mae_qtl'].idxmin(), 'version']

    model = make_model(best).fit(train, train['yield_qtl'])
    test['predicted_qtl'] = model.predict(test)
    usual = pd.read_csv(OUT / 'usual_yield.csv')
    rule = test[GROUP].merge(usual, on=GROUP, how='left', validate='many_to_one')['avg_yield_qtl'].set_axis(test.index)
    scores = pd.DataFrame([{'name': 'rule', 'mae_qtl': mae(test['yield_qtl'], rule)},
                           {'name': 'model', 'mae_qtl': mae(test['yield_qtl'], test['predicted_qtl'])}])

    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL)
    cv.to_csv(OUT / 'cv_scores.csv', index=False)
    test[['plot_id', 'harvest_qtl', 'yield_qtl', 'predicted_qtl']].round(2).to_csv(OUT / 'predictions.csv', index=False)
    scores.to_csv(OUT / 'model_scores.csv', index=False)
    print(best, cv, scores, sep='\n')


if __name__ == '__main__':
    main()
