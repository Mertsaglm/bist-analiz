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
