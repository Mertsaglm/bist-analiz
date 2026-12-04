import pandas as pd

from scripts.bist_calendar_target_trial import calendar_target


def test_half_session_counts_and_absent_or_rejected_bar_never_shifts():
    sessions = ['2026-10-27', '2026-10-28', '2026-10-30', '2026-11-02']
    rows = pd.DataFrame([
        {'symbol': symbol, 'date': day, 'open': 10, 'close': 10, 'low': 9, 'high': high,
         'volume': 100, 'total_close': close}
        for symbol, values in {'A': [(sessions[0], 11, 10), (sessions[2], 11, 11)],
                               'B': [(sessions[0], 11, 10), (sessions[1], 9, 11), (sessions[2], 11, 12)],
                               'C': [(sessions[0], 11, 10), (sessions[1], 11, 11)]}.items()
        for day, high, close in values
    ])
    result = calendar_target(rows, sessions, 1).query("date == '2026-10-27'").set_index('symbol')
    assert set(result.label_end) == {'2026-10-28'}
    assert result.loc[['A', 'B'], 'forward_pct'].isna().all()
    assert round(result.loc['C', 'forward_pct'], 8) == 10


def test_own_training_includes_bar_only_rows_and_scores_on_the_same_test(monkeypatch):
    from advisor import learning
    from scripts.bist_calendar_target_trial import compare_models

    base = pd.DataFrame({'signal': [1, 2, 3], 'forward_pct': [10., 20., 25.]})
    exact = base.assign(forward_pct=[10., 20., float('nan')])
    test = pd.DataFrame({'symbol': list('ABCDEF'), 'signal': range(6), 'forward_pct': range(6)})
    predictions = []

    def fit(frame, penalty):
        return {'training_rows': len(frame), 'training_dates': 1, 'mean': frame.forward_pct.mean()}

    def predict(model, frame):
        predictions.append(list(frame.symbol))
        return frame.signal * model['mean']

    monkeypatch.setattr(learning, 'fit', fit)
    monkeypatch.setattr(learning, 'predict', predict)
    out = compare_models(base, exact, test, base.forward_pct.notna(), exact.forward_pct.notna())
    assert [out[model]['train_rows'] for model in ('symbol_bar', 'market_session')] == [3, 2]
    assert out['symbol_bar']['model_sha256'] != out['market_session']['model_sha256']
    assert predictions == [list('ABCDEF'), list('ABCDEF')]
