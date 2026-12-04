"""Teslimden sonra BIST kapanışına ait telafi makbuzunu kaydet."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from advisor import notifications
from advisor.accounts import state_path
from advisor.ledger import Ledger, atomic_json, locked
from advisor.service import configuration


def run(root, now, *, history_ok):
    cfg = configuration(root)
    state = state_path(root, cfg)
    receipt_path = root / 'data/advisor/closing_status.json'
    with locked(state / '.lock'):
        ledger = Ledger(state / 'events.jsonl')
        snapshot = json.loads((state / 'latest.json').read_text())
        at = datetime.fromisoformat(snapshot['generated_at'])
        day = notifications.closing_day(snapshot, at)
        if day and not history_ok:
            snapshot['health']['errors'] = [
                *snapshot['health']['errors'], 'Beklenen SQL kapanışı eksik.'
            ]
        sent = notifications.publish(root, cfg, snapshot, ledger, now)
        if day:
            already_complete = any(event['kind'] == 'notification'
                                   and event['data'].get('report_day') == day
                                   and event['data'].get('closing_complete')
                                   for event in reversed(ledger.events))
            atomic_json(receipt_path, {'report_day': day, 'complete': already_complete,
                                       'delivered': notifications.delivered(ledger, snapshot)})
        return sent


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history-incomplete', action='store_true')
    args = parser.parse_args()
    print(json.dumps({'telegram_sent': run(Path.cwd(), datetime.now(timezone.utc),
                                          history_ok=not args.history_incomplete)}))
