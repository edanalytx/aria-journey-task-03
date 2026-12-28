"""A simple yield rule: the guess for a plot is the average of its seed and water group in 2023 and 2024."""
from pathlib import Path

import pandas as pd

DATA = Path('data/processed')
OUT = Path('reports/yield')
TEST_SEASON = 2025
GROUP = ['seed_type', 'watered']


def split(plots):
    return plots[plots['season'] < TEST_SEASON], plots[plots['season'] == TEST_SEASON]


def usual_yield(train):
    """Average of the yields of the plots, so that a large plot does not count more."""
    return train.groupby(GROUP)['yield_qtl'].agg(plots='size', avg_yield_qtl='mean').round(2).reset_index()


def rule_error(test, usual):
    rows = test.merge(usual[GROUP + ['avg_yield_qtl']], on=GROUP, how='left', validate='many_to_one')
    rows['error'] = (rows['avg_yield_qtl'] - rows['yield_qtl']).abs()
    return rows.groupby('seed_type')['error'].agg(plots='size', mae_qtl='mean').round(2).reset_index()


def summary(usual, error, rain):
    avg = usual.set_index(GROUP)['avg_yield_qtl']
    best, plain = avg[('Improved', 'Yes')], avg[('Local', 'No')]
    mae = error.set_index('seed_type')['mae_qtl']
    before, now = rain[rain.index < TEST_SEASON].mean(), rain[TEST_SEASON]
    word = 'less' if now < before else 'more'
    return '\n'.join([
        '# A simple yield rule', '',
        f'- Plots with improved seed and own water gave {best:.2f} quintals per acre in 2023 and 2024, '
        f'{best - plain:.2f} more than local seed without water ({plain:.2f}).',
        f"- On the plots of 2025 the rule is wrong by {mae['Improved']:.2f} quintals per acre for improved seed "
        f"and {mae['Local']:.2f} for local seed, on average.",
        f'- Rain differs between seasons and is not in the rule: the plots had {now:.0f} mm on average in 2025, '
        f'{abs(now - before):.0f} mm {word} than in the two seasons before.', ''])


def main():
    plots = pd.read_csv(DATA / 'plots.csv')
    train, test = split(plots)
    train.to_csv(DATA / 'train.csv', index=False)
    test.to_csv(DATA / 'test.csv', index=False)
    usual, rain = usual_yield(train), plots.groupby('season')['rain_mm'].mean()
    error = rule_error(test, usual)
    OUT.mkdir(parents=True, exist_ok=True)
    usual.to_csv(OUT / 'usual_yield.csv', index=False)
    error.to_csv(OUT / 'rule_error.csv', index=False)
    text = summary(usual, error, rain)
    (OUT / 'summary.md').write_text(text, encoding='utf-8')
    print(len(train), len(test), len(plots), usual, error, text, sep='\n')


if __name__ == '__main__':
    main()
