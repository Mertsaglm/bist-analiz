"""Aynı seansın SQL ve mühürlü görünümüyle BIST kapanış makbuzunu kaydet."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path

from advisor import calendar, notifications
from advisor.accounts import state_path
from advisor.ledger import Ledger, atomic_json, locked
from advisor.service import configuration


def plan(root, now, report_day=None):
    cfg = configuration(root)
    cfg['calendar'] = calendar.load(root)
    day = calendar.last_closed_session(now, cfg).isoformat()
    if report_day and report_day != day:
        raise ValueError('Kapanış telafisi son kapanmış seansa ait olmalı: ' + day)
    local = now.astimezone(calendar.IST)
    if day == local.date().isoformat():
        return day, False
    opening, _ = calendar.window(local.date(), cfg, 'observation')
    if day != (local.date() - timedelta(days=1)).isoformat() or local >= opening:
        return None, True
    return day, True


def run(root, now, *, history_ok, report_day=None, capture=False):
    cfg = configuration(root)
    cfg['calendar'] = calendar.load(root)
    state = state_path(root, cfg)
    receipt_path = root / 'data/advisor/closing_status.json'
    with locked(state / '.lock'):
        ledger = Ledger(state / 'events.jsonl')
        latest = state / 'latest.json'
        snapshot = json.loads(latest.read_text()) if latest.is_file() else None
        if not report_day:
            if not snapshot:
                return False
            report_day = notifications.closing_day(snapshot, datetime.fromisoformat(snapshot['generated_at']))
            if not report_day:
                return notifications.publish(root, cfg, snapshot, ledger, now)
        archived = state / 'closing' / (report_day + '.json')
        if capture:
            if not archived.exists() and notifications.archived_close(cfg, ledger, snapshot, report_day, now):
                atomic_json(archived, snapshot)
            return False
        if archived.is_file():
            snapshot = json.loads(archived.read_text())
        snapshot = notifications.archived_close(cfg, ledger, snapshot, report_day, now)
        if snapshot and not history_ok:
            snapshot['health']['closing_sql_missing'] = True
        sent = notifications.recover_closing(cfg, ledger, now, report_day, snapshot)
        receipt = next((event['data'] for event in reversed(ledger.events)
                        if event['kind'] == 'notification' and event['data'].get('report_day') == report_day), None)
        delivered = bool(receipt and receipt.get('message_id') is not None)
        atomic_json(receipt_path, {'report_day': report_day,
                                   'complete': delivered and receipt.get('closing_complete') is True,
                                   'delivered': delivered})
        return sent


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history-incomplete', action='store_true')
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--capture', action='store_true')
    args = parser.parse_args()
    root, now = Path.cwd(), datetime.now(timezone.utc)
    report_day = os.getenv('REPORT_DAY') or None
    if args.plan:
        day, archive_only = plan(root, now, report_day)
        print(f"report_day={day or ''}")
        print(f"archive_only={str(archive_only).lower()}")
    else:
        print(json.dumps({'telegram_sent': run(root, now, history_ok=not args.history_incomplete,
                                              report_day=report_day, capture=args.capture)}))
