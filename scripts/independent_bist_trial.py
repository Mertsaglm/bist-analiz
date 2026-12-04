"""Paper comparison of BIST entry gates on shared, sealed cycle inputs."""
from __future__ import annotations

import argparse
import gzip
import json
from collections import Counter
from datetime import date, datetime
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from advisor import calendar, corporate, costs, engine, history, policy, portfolio_candidates, service, universe
from advisor.accounts import state_path
from advisor.ledger import Ledger, cents, digest, locked

TRIAL = 'bist-filter-factorial-v1'
ARMS = {'control': (True, True), 'no-trend': (False, True),
        'no-rr': (True, False), 'neither': (False, False)}
BOOKS = (*ARMS, 'benchmark', 'cash')
RANKER = 'ridge20-calibrated-desc-ticker-asc-v1'


def advance(contexts, trial, cfg, start, end, membership, actions, *, not_before=None):
    calendar.require_coverage(start, end, cfg)
    terms = {'id': TRIAL, 'start': start, 'initial_try': 50_000, 'monthly_try': 5_000,
             'not_before': not_before.isoformat() if not_before else None,
             'arms': {key: list(value) for key, value in ARMS.items()}, 'ranker': RANKER,
             'code': portfolio_candidates._code_ids()[0],
             'settings': digest(portfolio_candidates._economic_settings(cfg))}
    old = next((r['data'] for r in trial.events if r['kind'] == 'trial_contract'), None)
    if old is not None and old != terms:
        raise ValueError('BIST deney sözleşmesi değişti.')
    marks = [e for e in trial.events if e['kind'] == 'trial_observation']
    last = datetime.fromisoformat(marks[-1]['at']) if marks else None
    for identity, x in contexts:
        at = datetime.fromisoformat(x['now']).astimezone(calendar.IST)
        day = at.date().isoformat()
        if not start <= day <= end or f'capsule:{identity}' in trial.keys or (not_before and at < not_before):
            continue
        if last and at <= last:
            raise ValueError('Kapsül gözlem sırası geriye gidiyor veya yineleniyor.')
        current = x['cfg']
        model = x['model']
        phase = calendar.phase(at, cfg)
        if phase == 'closed' or not x['quotes']:
            continue
        if current.get('entry_style', 'trend') != 'trend' or model.get('horizon_sessions', 20) != 20:
            raise ValueError('Kapsül deneyin Ridge 20 / trend sözleşmesiyle eşleşmiyor.')
        ridge = model.get('kind') == 'ridge' or ('kind' not in model and 'weights' in model)
        if model.get('ready') and not ridge:
            raise ValueError('Hazır modelin kimliği Ridge değil.')
        if not marks and not trial.events and (phase != 'entry' or not model.get('ready')):
            continue
        last = at
        trial.add('trial_contract', 'contract', at.isoformat(), **terms)
        for book in BOOKS:
            fund(trial, book, day, at.isoformat(), terms)
        runtime = {**current, 'calendar': cfg['calendar'], 'start_date': start, 'execution_phase': phase,
                   'blocked_symbols': dict(current.get('blocked_symbols', {}))}
        runtime['blocked_symbols'].update(corporate.reconcile(trial, actions, runtime, at, books=BOOKS))
        quotes = x['quotes']
        rows = x['rows']
        invalid_entry = set()
        for row in rows:
            symbol = row['symbol']
            quote = quotes.get(symbol)
            if quote is None or symbol in runtime['blocked_symbols']:
                continue
            d = policy.decision(row, x['forecasts'].get(symbol), model, runtime, quote, None, None, at)
            if d.get('target') is not None and d.get('price') is not None and (
                    not 0 < d['stop'] < d['price'] < d['target']):
                # Only entry is blocked. Existing positions keep their original protections.
                invalid_entry.add(symbol)
        signals = {}
        for book, (trend_gate, rr_gate) in ARMS.items():
            held = trial.account(book)['positions']
            candidate_rows = []
            for row in rows:
                if row['symbol'] not in held:
                    if row['symbol'] in invalid_entry:
                        row = {**row, 'quality_ok': False}
                    if not trend_gate and isinstance(row.get('trend50'), (int, float)) and row['trend50'] <= 0:
                        row = {**row, 'trend50': 1.0}
                candidate_rows.append(row)
            # The production risk positive check remains in policy.execute.
            # A disabled experimental threshold must never be serialized to JSON.
            arm_cfg = runtime if rr_gate else {**runtime, 'min_net_reward_risk': -float('inf')}
            decisions, _ = engine.run(trial, candidate_rows, x['forecasts'], model, arm_cfg, quotes, at,
                                      x.get('event_note'), book=book)
            signals[book] = dict(Counter(d['code'] for d in decisions))
        portfolio_candidates._core(trial, portfolio_candidates.core_quote_config(runtime), membership,
                                   {row['symbol']: row for row in rows}, quotes, at, book='benchmark')
        costs.accrue(trial, runtime, quotes, at, books=BOOKS)
        values = {book: {key: val[key] for key in ('equity_try', 'contributed_try')}
                  for book in BOOKS for val in [policy.value_account(trial.account(book), quotes, runtime, at)]}
        trial.add('trial_observation', f'capsule:{identity}', at.isoformat(), day=day,
                  model_id=model.get('id'), signals=signals, values=values)
    return summary(trial)


def fund(trial, book, day, stamp, terms):
    start = date.fromisoformat(terms['start']).replace(day=1)
    month = date.fromisoformat(day).replace(day=1)
    trial.add('contribution', f'{book}:initial', stamp, book=book,
              amount_cents=cents(terms['initial_try']), period=terms['start'])
    while month > start:
        period = month.isoformat()[:7]
        trial.add('contribution', f'{book}:monthly:{period}', stamp, book=book,
                  amount_cents=cents(terms['monthly_try']), period=period)
        month = date(month.year - (month.month == 1), 12 if month.month == 1 else month.month - 1, 1)


def summary(trial):
    days = {r['data']['day']: r['data']['values'] for r in trial.events if r['kind'] == 'trial_observation'}
    shared = [v for v in days.values() if all(p['equity_try'] is not None for p in v.values())]
    result = {}
    for book in BOOKS:
        nav = peak = 1.0
        drawdown = previous = funded = 0.0
        for values in shared:
            row = values[book]
            base = previous + row['contributed_try'] - funded
            if base > 0:
                nav *= row['equity_try'] / base
                peak = max(peak, nav)
                drawdown = min(drawdown, nav / peak - 1)
            previous, funded = row['equity_try'], row['contributed_try']
        result[book] = {'twr_pct': 100 * (nav - 1) if shared else None, 'equity_try': previous if shared else None,
                        'drawdown_pct': 100 * drawdown if shared else None,
                        'fills': len(trial.account(book)['fills'])}
    return {'trial': TRIAL, 'shared_sessions': len(shared), 'coverage_days': len(days),
            'arms': result, 'hash': trial.root_hash}


def archived_blob(path, git_root):
    if path.is_file():
        return path.read_bytes()
    if git_root is None:
        raise FileNotFoundError(f'Gerekli mühürlü arşiv nesnesi yerelde yok: {path.name}')
    relative = path.relative_to(git_root).as_posix()
    return subprocess.run(['git', 'show', f'HEAD:{relative}'], cwd=git_root,
                          capture_output=True, check=True, timeout=60).stdout


def archived_contexts(source, folder, start, end, seen, *, git_root=None):
    checked = set()
    module = Path(engine.__file__).parent
    for event in source.events:
        if event['kind'] != 'decision_capsule':
            continue
        row = event['data']
        day = datetime.fromisoformat(event['at']).astimezone(calendar.IST).date().isoformat()
        if not start <= day <= end or 'capsule:' + row['id'] in seen:
            continue
        if not re.fullmatch('[0-9a-f]{64}', row['id']):
            raise ValueError('Kapsül kimliği geçersiz.')
        path = folder / 'capsules' / (row['id'] + '.json.gz')
        envelope = json.loads(gzip.decompress(archived_blob(path, git_root)))
        payload = envelope['payload']
        if envelope['hash'] != row['id'] or digest(payload) != row['id']:
            raise ValueError('Kapsül mührü defterle eşleşmiyor.')
        if payload.get('schema') not in {1, 2}:
            raise ValueError('Kapsül sürümü desteklenmiyor.')
        ref = payload.get('source_ref') or row['id']
        if ref not in checked:
            if payload.get('schema') == 2:
                if not re.fullmatch('[0-9a-f]{64}', ref):
                    raise ValueError('Kapsül kaynak kimliği geçersiz.')
                source_path = path.parent / 'sources' / (ref + '.json.gz')
                source_code = json.loads(gzip.decompress(archived_blob(source_path, git_root)))
                if digest(source_code) != ref:
                    raise ValueError('Kapsül ortak nesnesinin mührü bozuk.')
            else:
                source_code = payload['source']
            for name in ('engine.py', 'learning.py', 'policy.py'):
                if source_code.get(name) != (module / name).read_text(encoding='utf-8'):
                    raise ValueError(f'Arşivdeki {name} sürümü deney sözleşmesinden farklı.')
            checked.add(ref)
        yield row['id'], payload['context']


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start', type=lambda d: date.fromisoformat(d).isoformat(), required=False)
    p.add_argument('--end', type=lambda d: date.fromisoformat(d).isoformat(), required=True)
    p.add_argument('--activate', action='store_true', help='İleri deney defterini açıkça etkinleştir.')
    p.add_argument('--not-before', type=datetime.fromisoformat,
                       help='Onayın verildiği ISO saat ve saat dilimi.')
    p.add_argument('--approved-run', action='store_true',
                     help='Yalnız onay dosyasında açılmış ileri deneyi otomatik sürdür.')
    args = p.parse_args()
    root = Path.cwd()
    trial_dir = root / 'data/research' / TRIAL
    if args.approved_run:
        if args.start or args.not_before or args.activate:
            p.error('Otomatik koşu tarih ve saatini onay dosyasından alır.')
        activation = json.loads((trial_dir / 'activation.json').read_text())
        args.start = date.fromisoformat(activation['start']).isoformat()
        args.not_before = datetime.fromisoformat(activation['approved_at'])
        if args.not_before.tzinfo is None or args.start < args.not_before.astimezone(calendar.IST).date().isoformat():
            p.error('Deney başlangıcı ileri seans onayından önce olamaz.')
        args.activate = True
    elif args.start is None:
        p.error('--start zorunlu.')
    not_before = args.not_before
    if args.activate and (not_before is None or not_before.tzinfo is None
                          or not_before > datetime.now(calendar.IST)):
        p.error('İleri koşu için saat dilimli ve geçmişteki onay zamanı gerekli.')
    cfg = service.configuration(root)
    today = datetime.now(calendar.IST).date().isoformat()
    if args.approved_run and args.end < args.start:
        print(json.dumps({'trial': TRIAL, 'status': 'first_session_pending'}))
        return
    if cfg['market'] != 'bist' or args.end < args.start or args.end > today:
        p.error('BIST için geçerli ve geleceğe taşmayan tarih aralığı gerekli.')
    cfg['calendar'] = calendar.load(root)
    state = state_path(root, cfg)
    if not (state / 'events.jsonl').is_file():
        p.error('Mühürlü kaynak defteri bulunamadı.')
    source = Ledger(state / 'events.jsonl')
    membership = universe.read(root)
    with history.connection(root, 'bist') as con:
        actions = [dict(r) for r in con.execute(
            'SELECT ticker,date,kind,value FROM corporate_actions WHERE date BETWEEN ? AND ?', (args.start, args.end))]
    if args.activate:
        path = trial_dir / 'events.jsonl'
        with locked(path.with_suffix('.lock')):
            if not args.approved_run and not path.exists() and args.start != today:
                p.error('İlk ileri koşunun tarihi bugün olmalı.')
            trial = Ledger(path)
            contexts = archived_contexts(source, state, args.start, args.end, trial.keys,
                                         git_root=root if args.approved_run else None)
            result = advance(contexts, trial, cfg, args.start, args.end, membership, actions, not_before=not_before)
            if trial.events:
                trial.save()
    else:
        with TemporaryDirectory() as tmp:
            result = advance(archived_contexts(source, state, args.start, args.end, ()),
                             Ledger(Path(tmp) / 'events.jsonl'), cfg, args.start, args.end, membership, actions)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
