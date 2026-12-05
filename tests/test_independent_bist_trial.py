from pathlib import Path

import pytest

from advisor import calendar, service
from advisor.ledger import Ledger
from scripts.independent_bist_trial import advance


def test_factorial_gates_and_replay_keep_shared_hard_controls(tmp_path):
    cfg = service.configuration(Path.cwd())
    cfg['calendar'] = calendar.load(Path.cwd())
    runtime = {**cfg, 'expected_analysis_date': '2026-12-02', 'require_next_quote': True,
               'core_expected_members': 30, 'minimum_cash_pct': 0}
    rows = [{'symbol': s, 'date': '2026-12-02', 'close': 100., 'quality_ok': True,
             'trend50': trend, 'rsi14': rsi, 'volatility20': 2., 'sector': s}
            for s, trend, rsi in [('AAA', 1., 50.), ('BBB', -1., 50.), ('CCC', 1., 85.)]]
    source = []
    for i in range(2):
        at = f'2026-12-03T11:{i}0:00+03:00'
        source.append((str(i), {'now': at, 'cfg': runtime,
                      'model': {'id': 'test-ridge', 'weights': [0.1], 'ready': True, 'horizon_sessions': 20},
                      'forecasts': {'AAA': 3., 'BBB': 3., 'CCC': 15.}, 'rows': rows,
                      'quotes': {row['symbol']: {'bid': 100., 'ask': 100., 'quoted_at': at,
                                                 'kind': 'delayed_last'} for row in rows}}))
    trial = Ledger(tmp_path / 'trial')
    result = advance(source, trial, cfg, '2026-12-03', '2026-12-03', [], [])
    assert {key: val['fills'] for key, val in result['arms'].items()} == {
        'control': 0, 'no-trend': 0, 'no-rr': 1, 'neither': 2, 'benchmark': 0, 'cash': 0}
    assert trial.account('neither')['contributed_cents'] == trial.account('cash')['contributed_cents'] == 5_000_000
    assert advance(source, trial, cfg, '2026-12-03', '2026-12-03', [], []) == result
    with pytest.raises(ValueError, match='sözleşmesi'):
        advance(source, trial, cfg, '2026-12-02', '2026-12-03', [], [])


def test_automatic_trial_is_independent_and_approval_gated():
    from pathlib import Path
    import yaml

    root = Path(__file__).resolve().parents[1] / '.github/workflows'
    trial = yaml.safe_load((root / 'independent-trial.yml').read_text())
    assert trial['concurrency']['group'] != 'repo-commit'
    assert trial['permissions'] == {'contents': 'write'}
    assert trial.get('on', trial.get(True))['schedule']
    job, = trial['jobs'].values()
    assert job['if'] == "github.ref == 'refs/heads/main'"
    assert 'activation.json' in job['steps'][1]['run']
    assert all(step['if'] == "steps.approval.outputs.active == 'true'" for step in job['steps'][2:])
    assert job['steps'][-1]['shell'] == 'bash'
    execution = job['steps'][-1]['run']
    assert 'git add "$TRIAL_DIR/latest.json"' in execution
    assert 'git add "$TRIAL_DIR/events.jsonl"' in execution
    assert 'secrets.' not in execution
    assert all('independent-trial' not in (root / name).read_text()
               for name in ('portfolio.yml', 'gunluk.yml'))


def test_failed_trial_cannot_reach_git_publication(tmp_path, monkeypatch):
    import os
    from pathlib import Path
    import subprocess
    import yaml

    workflow = Path(__file__).resolve().parents[1] / '.github/workflows/independent-trial.yml'
    run = yaml.safe_load(workflow.read_text())['jobs']['observe']['steps'][-1]['run']
    commands = tmp_path / 'bin'
    commands.mkdir()
    for name, body in {'pip': 'exit 0', 'python': 'exit 41',
                       'date': 'echo 2026-12-07', 'git': 'touch git-called'}.items():
        file = commands / name
        file.write_text('#!/bin/sh\n' + body + '\n')
        file.chmod(0o755)
    monkeypatch.setenv('PATH', f'{commands}:{os.environ["PATH"]}')
    monkeypatch.setenv('RUNNER_TEMP', str(tmp_path))
    result = subprocess.run(['bash', '-eo', 'pipefail', '-c', run], cwd=tmp_path)
    assert result.returncode == 41
    assert not (tmp_path / 'git-called').exists()
