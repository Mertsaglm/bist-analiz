"""GitHub'da eksik çevrimi veya raporu denetler; yazma işini ilgili workflow yürütür."""
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from advisor import calendar


def daily_slot(now, cfg):
    bist = cfg['market'] == 'bist'
    cutoff = (20, 50) if bist else (19, 50)
    if (now.hour, now.minute) >= cutoff:
        day = now.date()
    elif now.hour < 4:
        day = now.date() - timedelta(days=1)
    else:
        return None
    calendar.require_coverage(day.isoformat(), day.isoformat(), cfg)
    if bist and not calendar.trading_day(day, cfg):
        return None
    return now.replace(year=day.year, month=day.month, day=day.day,
                       hour=cutoff[0], minute=cutoff[1], second=0, microsecond=0)


def bist_closing_slot(now, cfg):
    day = calendar.last_closed_session(now, cfg)
    opening, _ = calendar.window(now.date(), cfg, 'observation')
    if day != now.date() and (day != now.date() - timedelta(days=1) or now >= opening):
        return None
    slot = datetime.combine(day, datetime.min.time(), tzinfo=calendar.IST).replace(hour=20, minute=50)
    return slot if now >= slot else None


def missing_cycle(now, cfg, status):
    day = now.date()
    calendar.require_coverage(day.isoformat(), day.isoformat(), cfg)
    opening, closing = calendar.window(day, cfg, 'observation')
    if not calendar.trading_day(day, cfg) or not opening <= now < closing:
        return None
    interval = timedelta(minutes=60 if cfg['market'] == 'bist' else 45)
    slot = opening + ((now - opening) // interval) * interval
    if now < opening + timedelta(minutes=15):
        return None
    since = max(opening, now - interval)
    _, execution_close = calendar.window(day, cfg)
    if now >= execution_close:
        since = max(since, execution_close)
        slot = max(slot, execution_close)
    if status and status.get('ok') is True and status.get('skipped') is False:
        at = datetime.fromisoformat(status['at'])
        if since <= at <= now:
            return None
    return slot


def recently_requested(runs, now, slot, *, retry_completed=False, closing=False):
    failed_recoveries = 0
    # Sabah ayrı deneme hakkı alır: gece eksik olan kaynak kapanışı açılmış olabilir.
    if closing and slot.date() < now.date():
        slot = now.replace(hour=0, minute=0, second=0, microsecond=0)
    for run in runs:
        at = datetime.fromisoformat(run['created_at'].replace('Z', '+00:00'))
        if run['status'] != 'completed' or at >= now - timedelta(minutes=10):
            return True
        if (at >= slot and run['event'] == 'workflow_dispatch'
                and run['actor']['login'] == 'github-actions[bot]'):
            if closing and run.get('display_title') != 'BIST kapanış telafisi':
                continue
            if not retry_completed and run.get('conclusion') not in ('failure', 'timed_out', 'cancelled'):
                return True
            failed_recoveries += 1
    # Aynı zaman aralığında ilk telafi başarısızsa bir kez daha dene.
    return failed_recoveries >= 2


def api(path, *, raw=False, missing_ok=False, payload=None):
    headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
               'Accept': 'application/vnd.github.raw+json' if raw else 'application/vnd.github+json',
               'X-GitHub-Api-Version': '2022-11-28'}
    data = None if payload is None else json.dumps(payload).encode()
    request = Request('https://api.github.com/repos/' + os.environ['GITHUB_REPOSITORY'] + '/' + path,
                      headers=headers, data=data)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=20) as response:
                body = response.read()
            break
        except HTTPError as error:
            if missing_ok and error.code == 404:
                return None
            print('GitHub API', 'okuma' if payload is None else 'tetikleme', error.code, 'deneme', attempt + 1)
            if payload is not None or error.code not in (502, 503, 504) or attempt == 2:
                raise
            time.sleep(2 ** attempt)
    return json.loads(body) if body else None


def dispatch(workflow, slot, now, inputs=None):
    path = 'actions/workflows/' + workflow
    runs = api(path + '/runs?branch=main&per_page=100')['workflow_runs']
    closing = (inputs or {}).get('closing_refresh') == 'true'
    if recently_requested(runs, now, slot, retry_completed=workflow == 'portfolio.yml', closing=closing):
        print(workflow, 'bekleyen, yeni veya aynı aralık için telafi koşusu var')
        return False
    api(path + '/dispatches', payload={'ref': 'main', 'inputs': inputs or {}})
    print(workflow, 'telafi istendi', slot.isoformat())
    return True


def main():
    root = Path.cwd()
    cfg = json.loads((root / 'advisor/config.json').read_text())
    cfg['calendar'] = calendar.load(root)
    now = datetime.now(calendar.IST)
    bist = cfg['market'] == 'bist'
    slot = daily_slot(now, cfg)
    if slot:
        name = 'gunluk' if bist else 'rapor'
        report = f'reports/{name}_{slot.date()}.md'
        if api('contents/' + report + '?ref=main', missing_ok=True) is None:
            if dispatch('gunluk.yml' if bist else 'daily.yml', slot, now):
                return
    closing_slot = bist_closing_slot(now, cfg) if bist else None
    if closing_slot:
        report_day = closing_slot.date().isoformat()
        receipt = api('contents/data/advisor/closing_status.json?ref=main', raw=True, missing_ok=True) or {}
        if not (receipt.get('report_day') == report_day
                and receipt.get('complete') is True and receipt.get('delivered') is True):
            dispatch('portfolio.yml', closing_slot, now,
                     {'closing_refresh': 'true', 'report_day': report_day})
            return
    if missing_cycle(now, cfg, None):
        latest = api('contents/data/advisor/latest.json?ref=main', raw=True, missing_ok=True)
        status = None
        if latest and latest.get('market') == cfg['market']:
            health = latest.get('health', {})
            complete = (health.get('expected_quotes', 0) > 0
                        and health.get('quote_coverage') == health['expected_quotes']
                        and not health.get('errors') and not health.get('analysis_issues'))
            observed_phase = latest.get('monitoring', {}).get('phase')
            expected_phase = calendar.phase(now, cfg)
            accepted = ('valuation',) if expected_phase == 'valuation' else ('entry', 'protection')
            if complete and observed_phase in accepted:
                status = {'ok': True, 'skipped': False, 'at': latest['generated_at']}
        slot = missing_cycle(now, cfg, status)
        if slot:
            dispatch('portfolio.yml', slot, now, {'manual_run': 'true'} if bist else {})
            return
    print('Telafi gerekmiyor.')


if __name__ == '__main__':
    main()
