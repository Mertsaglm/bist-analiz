"""Evaluate the pre-registered December 2026 BIST forecast maturities."""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
from contextlib import ExitStack
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from advisor import calendar, history, policy
from advisor.ledger import atomic_json, cents, digest


TRIALS = (
    ('2026-12-15', 'bist-forward-2026-11-17.json',
     '2354490035c5b8ae78ab3c3adf0c1788cf4c5f76d28f8a1de0fe8482f93097e7'),
    ('2026-12-22', 'champion-challenger-2026-11-24/bist-momentum-forward.json',
     '541ae1bc00f90b739027ce917f0234f9de22167cd0c135c8621067b491948d3f'),
    ('2026-12-22', 'forecast-research-2026-11-25/bist-shadow.json',
     '41bfe1da1804254bbed3a0e5ca24ae8e56c5f47fa28e1b218972642b6c74f806'),
)
EXPECTED = {'bist-forward-2026-11-17.json': 32, 'bist-momentum-forward.json': 30, 'bist-shadow.json': 29}
FINAL_ATTEMPT = datetime(2026, 12, 31, 20, 25, tzinfo=calendar.IST)
CAPITAL_CENTS = 5_000_000
COSTS = {'market': 'bist', 'commission_rate': 0.002, 'commission_min_try': 1.0,
         'commission_bsmv_rate': 0.05, 'exchange_fee_rate': 0.00003, 'slippage_bps': 5}


def load_trial(path, maturity, seal):
    record = json.loads(path.read_text(encoding='utf-8'))
    if 'trial' in record:
        trial = record['trial']
        if record['sha256'] != seal or digest(trial) != seal:
            raise ValueError(f'Tahmin mührü uyuşmuyor: {path.name}')
        rows = pd.DataFrame(trial['scores']).drop(columns=['total_close'], errors='ignore')
        start = trial['asof']
    else:
        trial = {key: value for key, value in record.items() if key != 'receipt_hash'}
        if record['receipt_hash'] != seal or digest(trial) != seal:
            raise ValueError(f'Momentum makbuzu uyuşmuyor: {path.name}')
        rows = pd.DataFrame(trial['ranks']).rename(columns={'score_pct': 'momentum-120-20'}).drop(columns='rank')
        start = trial['data_date']
    if maturity != trial['maturity'] or len(rows) < 5 or rows.symbol.duplicated().any():
        raise ValueError(f'Mühürlü vade veya semboller geçersiz: {path.name}')
    return start, rows.set_index('symbol')


def price_rows(con, start, entry, end, symbols):
    raw = pd.read_sql_query("""SELECT ticker AS symbol,date,o AS open,h AS high,l AS low,c AS close,
        v AS volume,c_tr AS total_close FROM bars_daily WHERE date IN (?,?,?)""",
                            con, params=(start, entry, end))
    raw = raw[raw.symbol.isin(symbols)]
    valid = raw[['open', 'high', 'low', 'close', 'volume', 'total_close']].apply(
        lambda column: column.map(lambda x: x is not None and math.isfinite(x) and x > 0)).all(axis=1)
    valid &= raw.low.le(raw[['open', 'close']].min(axis=1)) & raw.high.ge(raw[['open', 'close']].max(axis=1))
    return raw[valid]


def net_return(symbols, entry_bars, exit_prices):
    share, remainder = divmod(CAPITAL_CENTS, len(symbols))
    ending = remainder
    for symbol in symbols:
        bar = entry_bars.loc[symbol]
        buy = policy.execution_price({'ask': bar.open}, COSTS, 'BUY')
        quantity = policy.quantity_for(share, buy, COSTS)
        bought = float(quantity) * buy
        adjusted_open = bar.open * bar.total_close / bar.close
        adjusted_exit_in_entry_units = bar.open * exit_prices.loc[symbol] / adjusted_open
        sell = policy.execution_price({'bid': adjusted_exit_in_entry_units}, COSTS, 'SELL')
        sold = float(quantity) * sell
        ending += share - cents(bought) - policy.fee(COSTS, bought, 'BUY') + cents(sold) - policy.fee(COSTS, sold, 'SELL')
    return (ending / CAPITAL_CENTS - 1) * 100


def measure(rows, scores, start, entry, end):
    close = rows.pivot(index='symbol', columns='date', values='total_close').reindex(
        index=scores.index, columns=[start, end])
    missing = close.index[close.isna().any(axis=1)].tolist()
    entry_bars = rows[rows.date == entry].set_index('symbol')
    missing_entry = scores.index.difference(entry_bars.index).tolist()
    info = {'asof': start, 'entry_date': entry, 'maturity': end, 'independent_sessions': 1,
            'expected': len(scores), 'matched': len(scores) - len(missing),
            'missing_closes': missing, 'missing_open': missing_entry}
    if missing or missing_entry:
        return dict(info, status='eksik fiyat', independent_sessions=0)

    gross = (close[end] / close[start] - 1) * 100
    passive = net_return(sorted(scores.index), entry_bars, close[end])
    metrics = {}
    for name, forecast in scores.items():
        ranked = pd.DataFrame({'score': forecast, 'symbol': scores.index}, index=scores.index.rename(None))
        top = ranked.sort_values(['score', 'symbol'], ascending=[False, True]).index[:5].tolist()
        ic = forecast.rank().corr(gross.rank()) if forecast.nunique() > 1 and gross.nunique() > 1 else None
        net = net_return(top, entry_bars, close[end])
        metrics[name] = {'rank_ic': None if ic is None else float(ic),
                         'top5': top, 'top5_gross_gap_pp': float(gross.loc[top].mean() - gross.mean()),
                         'top5_net_pct': net, 'top5_net_gap_passive_pp': net - passive,
                         'top5_net_gap_cash_pp': net}
    return dict(info, status='ölçüldü', costs=COSTS, initial_try=CAPITAL_CENTS / 100,
                passive_net_pct=passive, cash_net_pct=0, metrics=metrics)


def measure_due(root, now, dump=None):
    now = now.astimezone(calendar.IST)
    if not date(2026, 12, 15) <= now.date() <= date(2027, 1, 7):
        return []
    cal = {'calendar': calendar.load(root)}
    archive_day = calendar.last_closed_session(now, cal).isoformat()
    pending = []
    for end, name, seal in TRIALS:
        output = root / 'reports/bist-maturity-2026-12' / Path(name).name
        if end > archive_day:
            continue
        if output.exists():
            record = json.loads(output.read_text(encoding='utf-8'))
            if record['sha256'] != digest(record['result']) or record['result']['forecast_sha256'] != seal:
                raise ValueError(f'Sonuç mührü bozuk: {output.name}')
            continue
        pending.append((end, name, seal, output))
    results = []
    if not pending:
        return results
    failures = (OSError, ValueError, KeyError, sqlite3.Error)
    with ExitStack() as stack:
        connection_error = None
        try:
            con = stack.enter_context(history.connection(root, 'bist', dump_path=dump))
        except failures as exc:
            connection_error = exc
        for end, name, seal, output in pending:
            try:
                if connection_error:
                    raise connection_error
                start, scores = load_trial(root / 'reports' / name, end, seal)
                calendar.require_coverage(start, end, cal)
                entry = calendar.add_sessions(start, 1, cal)
                prices = price_rows(con, start, entry, end, scores.index)
                result = measure(prices, scores, start, entry, end)
                if result['status'] == 'ölçüldü':
                    result['price_input_sha256'] = digest(json.loads(prices.sort_values(['symbol', 'date']).to_json(
                        orient='records', double_precision=15)))
            except failures as exc:
                result = {'status': 'ölçüm hatası', 'maturity': end, 'expected': EXPECTED.get(Path(name).name),
                          'matched': None, 'missing_open': None, 'missing_closes': None,
                          'error_type': type(exc).__name__}
            measured = result['status'] == 'ölçüldü'
            terminal = not measured and now >= FINAL_ATTEMPT
            result.update(forecast_sha256=seal, protocol='bist-maturity-2026-12-v1',
                          measurement_date=now.date().isoformat(), terminal_failure=terminal)
            if measured or terminal:
                atomic_json(output, {'sha256': digest(result), 'result': result})
            results.append({'file': output.name, **{key: result[key] for key in
                            ('status', 'expected', 'matched', 'missing_open', 'missing_closes', 'terminal_failure')}})
    return results


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path.cwd())
    args = p.parse_args()
    results = measure_due(args.root, datetime.now(calendar.IST))
    print(json.dumps(results, ensure_ascii=False))
    raise SystemExit(2 if any(result['terminal_failure'] for result in results) else 0)
