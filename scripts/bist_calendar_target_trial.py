"""Offline comparison of the bar-count target and a dated BIST session target."""
from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from advisor import calendar, history, learning
from scripts.bist_market_target_audit import market_target


CANDIDATE = 'bist-market-session-target-v2'
HORIZON = 20


def verified_sessions(root, start, end):
    cfg = {'calendar': calendar.load(root)}
    if start.year < 2025 or end.year > 2026:
        raise ValueError('Bu araştırma için doğrulanmış takvim 2025–2026.')
    calendar.require_coverage(start.isoformat(), end.isoformat(), cfg)
    days = (start + timedelta(days=i) for i in range((end - start).days + 1))
    return [day.isoformat() for day in days if calendar.trading_day(day, cfg)]


def calendar_target(features, sessions, horizon=HORIZON):
    prices = features.copy()
    valid = (prices.open.gt(0) & prices.low.gt(0) & prices.volume.gt(0)
             & prices.low.le(prices[['open', 'close']].min(axis=1))
             & prices.high.ge(prices[['open', 'close']].max(axis=1)))
    prices.loc[~valid, 'total_close'] = np.nan
    return market_target(prices, sessions, horizon)


def evaluate(frame, sessions, test_start, horizon=HORIZON):
    base = learning.features(frame, horizon)
    exact = calendar_target(base, sessions, horizon)
    names = learning.FEATURES
    eligible = base.quality_ok & base[names].notna().all(axis=1)
    paired = eligible & base.forward_pct.notna() & exact.forward_pct.notna()
    sample = [day for day in sessions[:-horizon] if day >= test_start][::horizon]
    evaluations = []
    for day in sample:
        train = paired & base.label_end.lt(day) & exact.label_end.lt(day) & base.date.ge(sessions[0])
        if base.loc[train, 'date'].nunique() < 126:
            continue
        test_mask = eligible & exact.forward_pct.notna() & base.date.eq(day)
        test = exact.loc[test_mask].sort_values('symbol')
        actual = test.forward_pct.reset_index(drop=True)
        if len(test) < 5 or actual.nunique() < 2:
            continue
        results = {}
        for name, source in (('symbol_bar', base), ('market_session', exact)):
            model = learning.fit(source.loc[train], 20.0)
            scored = test.assign(predicted=learning.predict(model, test)).reset_index(drop=True)
            top = scored.sort_values(['predicted', 'symbol'], ascending=[False, True]).head(5)
            corr = scored.predicted.rank().corr(actual.rank()) if scored.predicted.nunique() > 1 else None
            results[name] = {'rank_ic': None if corr is None else float(corr),
                             'top5_gross_gap_pp': float(top.forward_pct.mean() - actual.mean())}
        evaluations.append({'signal': day, 'maturity': test.label_end.iloc[0], 'symbols': len(test),
                            'train_rows': int(train.sum()), 'metrics': results})
    scoped = eligible & base.date.isin(sessions[:-horizon])
    return {'candidate': CANDIDATE, 'horizon': horizon, 'scheduled_signal_dates': sample,
            'paired_periods': len(evaluations), 'eligible_rows': int(scoped.sum()),
            'missing_exact_labels': int((scoped & exact.forward_pct.isna()).sum()),
            'bar_labels_with_missing_exact_close': int((scoped & base.forward_pct.notna() & exact.forward_pct.isna()).sum()),
            'different_maturities_when_both_exist': int((scoped & paired & base.label_end.ne(exact.label_end)).sum()),
            'periods': evaluations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asof', type=date.fromisoformat, required=True)
    parser.add_argument('--test-start', default='2026-07-01')
    parser.add_argument('--dump', type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    sessions = verified_sessions(root, date(2025, 1, 1), args.asof)
    with history.connection(root, 'bist', dump_path=args.dump) as con:
        frame = history.load(con, 'bist', args.asof.isoformat())
    print(json.dumps(evaluate(frame, sessions, args.test_start), ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
