from datetime import datetime
import json

import pandas as pd
import pytest

from advisor import calendar, history
from advisor.ledger import digest
from scripts import bist_maturity


def test_future_missing_and_complete_results_are_distinct_and_immutable(tmp_path, monkeypatch):
    day = '2026-12-15'
    start, entry = '2026-11-17', '2026-11-18'
    scores = [{'symbol': sym, 'ridge': i} for i, sym in enumerate('ABCDEF')]
    trial = {'asof': start, 'maturity': day, 'scores': scores}
    seal = digest(trial)
    folder = tmp_path / 'reports'
    folder.mkdir()
    (folder / 'trial.json').write_text(json.dumps({'sha256': seal, 'trial': trial}))
    (tmp_path / 'holidays_tr.yaml').write_text('tam_gun:\n  2026: []\n')
    monkeypatch.setattr(bist_maturity, 'TRIALS', ((day, 'trial.json', seal),))
    rows = pd.DataFrame([{'symbol': sym, 'date': date, 'total_close': 10 + i * (date == day),
                          'open': 10, 'close': 10}
                         for i, sym in enumerate('ABCDEF') for date in (start, entry, day)])
    from contextlib import nullcontext
    monkeypatch.setattr(history, 'connection', lambda *a, **kw: nullcontext('archive'))
    price_rows = rows[rows.symbol != 'F']
    monkeypatch.setattr(bist_maturity, 'price_rows', lambda *a: price_rows)
    early = datetime(2026, 12, 15, 17, tzinfo=calendar.IST)
    evening = early.replace(hour=23)
    assert bist_maturity.measure_due(tmp_path, early) == []
    [incomplete] = bist_maturity.measure_due(tmp_path, evening)
    assert incomplete['status'] == 'eksik fiyat'
    assert incomplete['matched'] == 5
    path = folder / 'bist-maturity-2026-12/trial.json'
    assert not path.exists()
    price_rows = rows
    [complete] = bist_maturity.measure_due(tmp_path, evening)
    assert complete['matched'] == 6
    record = json.loads(path.read_text())
    assert record['sha256'] == digest(record['result'])
    assert record['result']['metrics']['ridge']['rank_ic'] == pytest.approx(1)
    assert record['result']['metrics']['ridge']['top5'][0] == 'F'
    assert bist_maturity.measure_due(tmp_path, evening) == []
    assert json.loads(path.read_text()) == record
