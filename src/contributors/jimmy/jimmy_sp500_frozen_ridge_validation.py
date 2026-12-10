"""Explicitly authorised validation, separate from Agent 2's training-only loader.

Prepare on training first; evaluate an immutable protocol once. Never reads test.
"""
import argparse
import json
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import exchange_calendars as xcals
from src.agent1.validation import validate
from src.agent2.records import load_config, write_json
from src.agent2.data import digest, load_snapshot, close_time
from src.agent2.backtesting import build_examples
from src.agent2.models import ReturnModel
from src.agent2.metrics import summarise

SOURCE = Path(__file__).resolve()
SPLIT = Path('data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01').resolve()
CONFIG = Path('data/agent2/configs/jimmy/2026-10-27-sp500-momentum-training-r01/jimmy_sp500_momentum_training_expanding_r01.json')

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def restore(state):
    model = ReturnModel(state['model'], state['alpha'])
    model.mean_, model.scale_, model.coef_ = [np.array(state[k]) for k in ('mean', 'scale', 'coefficients')]
    model.intercept_ = state['intercept']
    model.rank_ = state.get('rank', 0)
    return model

def bootstrap(delta, block, repetitions=2000):
    rng = np.random.default_rng(20261101)
    n = len(delta)
    starts = rng.integers(n, size=(repetitions, (n + block - 1)//block))
    indexes = ((starts[..., None] + np.arange(block)) % n).reshape(repetitions, -1)[:, :n]
    return [float(v) for v in np.quantile(delta[indexes].mean(axis=1), [.025, .975])]

def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    cfg = load_config(CONFIG)
    train, checks = load_snapshot(cfg['datasets']['price'], cfg['access'], cfg['timing'])
    examples, exclusions = build_examples({'price': train}, cfg)
    freeze = pd.Timestamp('2020-01-30T23:59:59Z')
    eligible = [e for e in examples if e['label_available_at'] <= freeze]
    assert eligible and max(e['target_time'] for e in eligible) < pd.Timestamp('2020-01-31T00:00:00Z')
    states = {name: ReturnModel(name, 1).fit([e['x'] for e in eligible], [e['y'] for e in eligible]).state()
              for name in ('no_change', 'ols', 'ridge')}
    split = read(SPLIT / 'split_manifest.json')
    # Reading split metadata does not open validation or test values.
    val = split['partitions']['validation']
    protocol = {'author': 'Jimmy', 'created_at': datetime.now(timezone.utc).isoformat(),
        'scope': 'User authorised validation via request to carry out steps 2-5; final test remains gated',
        'script_sha256': digest(SOURCE), 'training_config': cfg,
        'training_csv_sha256': digest(cfg['datasets']['price']['csv']), 'training_checks': checks,
        'training_examples': len(eligible), 'latest_label_available': str(max(e['label_available_at'] for e in eligible)),
        'historical_fit_cutoff': str(freeze), 'states': states,
        'validation': val, 'evaluation_origin_start': '2020-01-31T12:00:00Z',
        'evaluation_origin_end': '2023-06-02T12:00:00Z',
        'primary': 'ridge', 'alpha': 1, 'factor': 'five-session fractional momentum',
        'fit_policy': 'All matured training examples; frozen coefficients/scaling throughout validation; no updates',
        'benchmark': 'unchanged last available close; OLS diagnostic only',
        'timing': 'Exploratory: one hour after XNYS close; revisions unverified',
        'acceptance': ['Ridge MAPE below unchanged price',
            'Upper 95% circular block-bootstrap CI for mean paired APE difference below zero; primary block 8 origins',
            'Ridge maximum APE no worse than unchanged price'],
        'bootstrap': {'repetitions': 2000, 'seed': 20261101, 'primary_block': 8, 'sensitivity_blocks': [4, 13]},
        'test_access': False, 'no_group_approval_created': True,
        'limitations': ['Frozen evaluation differs from original repeatedly refitted backtests',
            'Small prior training gains known before protocol; validation results not yet read',
            'Bootstrap assumes local dependence/stability; not proof of out-of-sample robustness',
            'Unknown historical publication/revision evidence prevents strict Agent 3 execution'],
        'training_exclusions': exclusions}
    write_json(root / 'protocol.json', protocol, exclusive=True)
    (root / 'protocol.sha256').write_text(digest(root / 'protocol.json'), encoding='ascii')
    print(json.dumps({'status': 'protocol_frozen_before_validation_access', 'training_examples': len(eligible),
        'protocol_sha256': digest(root / 'protocol.json')}))

def evaluate(root):
    assert digest(root / 'protocol.json') == (root / 'protocol.sha256').read_text()
    p = read(root / 'protocol.json')
    assert digest(SOURCE) == p['script_sha256'] and not p['test_access']
    # Reserve the single evaluation before any validation CSV is opened. Preserve failed attempts.
    write_json(root / 'validation_access.json', {'opened_at': datetime.now(timezone.utc).isoformat(),
        'partition': 'validation', 'authorised': True, 'test_access': False,
        'protocol_sha256': digest(root / 'protocol.json')}, exclusive=True)
    val = p['validation']
    csv = SPLIT / val['csv']
    assert csv.parent.name == 'validation' and digest(csv) == val['csv_sha256']
    manifest = csv.parent / 'manifest.json'
    assert digest(manifest) == val['manifest_sha256']
    cfg = p['training_config']
    training, _ = load_snapshot(cfg['datasets']['price'], cfg['access'], cfg['timing'])
    v = pd.read_csv(csv)
    assert len(v) == val['rows'] and v.date.min() == val['start'] and v.date.max() == val['end']
    quality = validate(v, read(manifest)['spec'], val['start'], val['end'])
    if quality['requires_review']:
        raise ValueError('Validation quality requires review; no model comparisons performed')
    assert v.source.eq('yahoo').all() and v.unit.eq('index_points').all() and v.dataset_id.eq('sp500_price').all()
    assert v.available_at.isna().all(), 'Unexpected availability metadata: review rather than silently change policy'
    v['event_time'] = [close_time(d, {'calendar': 'XNYS'}) for d in v.date]
    v['available_time'] = v.event_time + pd.Timedelta(hours=1)
    combined = pd.concat([training, v], ignore_index=True)
    sessions = xcals.get_calendar('XNYS', start=combined.date.min(), end=combined.date.max()).sessions
    ordinal = {str(d.date()): i for i,d in enumerate(sessions)}
    combined['calendar_ordinal'] = combined.date.map(ordinal)
    cfg['origins'] = [str(t) for t in pd.date_range(p['evaluation_origin_start'], p['evaluation_origin_end'], freq='W-FRI')]
    examples, exclusions = build_examples({'price': combined}, cfg)
    rows = []
    for e in examples:
        assert str(e['target_time'].date()) >= val['start'] and str(e['target_time'].date()) <= val['end']
        assert all(pd.Timestamp(t) <= e['origin'] for t in e['feature_available_at'])
        assert e['base_available_at'] <= e['origin']
        for name,state in p['states'].items():
            estimate = e['base'] * (1 + float(restore(state).predict([e['x']])[0]))
            assert np.isfinite(estimate) and estimate > 0
            rows.append({'origin': str(e['origin']), 'model': name, 'actual': e['actual'],
                'predicted': estimate, 'base': e['base'], 'target_time': str(e['target_time']),
                'feature': e['x'][0], 'feature_available_at': e['feature_available_at'][0]})
    predictions = pd.DataFrame(rows)
    metrics = summarise(predictions)
    ridge = predictions[predictions.model == 'ridge'].set_index('origin')
    base = predictions[predictions.model == 'no_change'].set_index('origin')
    assert ridge.index.equals(base.index)
    delta = (100*(ridge.predicted-ridge.actual).abs()/ridge.actual - 100*(base.predicted-base.actual).abs()/base.actual).to_numpy()
    intervals = {str(b): bootstrap(delta,b) for b in (4,8,13)}
    gates = {'average_error_improved': metrics['ridge']['mape'] < metrics['no_change']['mape'],
        'paired_interval_below_zero': intervals['8'][1] < 0,
        'maximum_error_not_worse': metrics['ridge']['worst_ape'] <= metrics['no_change']['worst_ape']}
    predictions.to_csv(root / 'validation_predictions.csv', index=False)
    write_json(root / 'results.json', {'status': 'exploratory_validation_completed', 'metrics': metrics,
        'quality': quality, 'exclusions': exclusions, 'paired_ape_delta_mean': float(delta.mean()),
        'bootstrap_95_intervals': intervals, 'acceptance_checks': gates, 'passes_all': all(gates.values()),
        'test_opened': False, 'production_readiness': False,
        'approval_status': 'No group or official-model approval created'}, exclusive=True)
    write_json(root / 'integrity.json', {f.name: digest(f) for f in root.iterdir() if f.is_file()}, exclusive=True)
    print(json.dumps({'origins': len(ridge), 'metrics': {n: {k:m[k] for k in ('mape','worst_ape','relative_mape_improvement_pct')} for n,m in metrics.items()},
        'intervals': intervals, 'gates': gates, 'test_opened': False}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare','evaluate'])
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    (prepare if args.action == 'prepare' else evaluate)(Path(args.output).resolve())
