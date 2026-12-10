"""Predeclared training-only S&P factor/policy comparisons; never opens holdouts."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.agent2.data import load_snapshot
from src.agent2.backtesting import build_examples, eligible_training
from src.agent2.models import ReturnModel
from src.agent2.metrics import accuracy

CONFIG = Path('data/agent2/configs/jimmy/2026-10-27-sp500-momentum-training-r01/jimmy_sp500_momentum_training_expanding_r01.json')


def predict_examples(examples, start, policy):
    if policy not in ('frozen', 'weekly_refit'):
        raise ValueError('Unsupported policy')
    fixed = eligible_training(examples, start, {'kind': 'expanding'})
    if len(fixed) < 52:
        raise ValueError('Insufficient pre-evaluation training')
    model = None
    rows, audit = [], []
    for e in examples:
        if e['origin'] < start:
            continue
        train = fixed if policy == 'frozen' else eligible_training(examples, e['origin'], {'kind': 'expanding'})
        if model is None or policy == 'weekly_refit':
            model = ReturnModel('ridge', 1).fit([t['x'] for t in train], [t['y'] for t in train])
            assert max(t['label_available_at'] for t in train) <= e['origin']
            audit.append(dict(origin=str(e['origin']), n_train=len(train),
                              latest_label_available=str(max(t['label_available_at'] for t in train)), state=model.state()))
        assert all(pd.Timestamp(t) <= e['origin'] for t in e['feature_available_at'])
        estimate = e['base'] * (1 + float(model.predict([e['x']])[0]))
        if not np.isfinite(estimate) or estimate <= 0:
            raise ValueError('Invalid predicted price; preserve failed run')
        rows.append(dict(origin=str(e['origin']), target_time=str(e['target_time']), actual=e['actual'],
                         predicted=estimate, benchmark=e['base'], features=e['x']))
    return pd.DataFrame(rows), audit


def score(frame, column):
    result = accuracy(frame.actual, frame[column])
    ape = 100 * np.abs(frame[column].to_numpy() - frame.actual.to_numpy()) / frame.actual.to_numpy()
    result['mean_worst_decile_ape'] = float(np.sort(ape)[-max(1, int(np.ceil(len(ape) / 10))):].mean())
    return result


def run(output):
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    cfg = json.loads(CONFIG.read_text())
    variants = [('momentum5', [('momentum', 5)]), ('momentum20', [('momentum', 20)]),
                ('momentum5_vol20', [('momentum', 5), ('volatility', 20)])]
    protocol = dict(author='Jimmy', training_only=True, predeclared_before_this_run=True,
                    variants=variants, policies=['frozen', 'weekly_refit'], ridge_alpha=1,
                    evaluation_start='2015-01-02T12:00:00Z', chronological_regimes='calendar year',
                    metrics=['MAPE', 'RMSE', 'worst APE', '95th percentile APE', 'mean worst-decile APE'],
                    selection_rule='Descriptive only; no automatic winner, holdout access or approval',
                    known_prior_validation='Already exposed in r02; this follow-up is not independent confirmation',
                    availability='One hour after XNYS close assumed; historical publication/revisions unverified',
                    source_config=cfg, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out / 'protocol.json').write_text(json.dumps(protocol, indent=2))
    frame, checks = load_snapshot(cfg['datasets']['price'], cfg['access'], cfg['timing'])
    results, common = {}, None
    for name, factors in variants:
        case = copy.deepcopy(cfg)
        case['factors'] = [dict(dataset='price', kind=kind, lookback=lookback) for kind, lookback in factors]
        examples, excluded = build_examples({'price': frame}, case)
        assert all(e['target_time'] <= frame.event_time.max() for e in examples)
        for policy in protocol['policies']:
            predictions, audit = predict_examples(examples, pd.Timestamp(protocol['evaluation_start']), policy)
            origins = predictions.origin.tolist()
            if common is None:
                common = origins
            assert origins == common, 'Comparisons require identical origins'
            key = f'{name}_{policy}'
            predictions.to_csv(out / f'{key}_predictions.csv', index=False)
            (out / f'{key}_fit_audit.json').write_text(json.dumps(audit, indent=2))
            overall = dict(ridge=score(predictions, 'predicted'), benchmark=score(predictions, 'benchmark'))
            annual = {}
            for year, group in predictions.groupby(pd.to_datetime(predictions.origin, utc=True).dt.year):
                annual[str(year)] = dict(ridge=score(group, 'predicted'), benchmark=score(group, 'benchmark'))
            results[key] = dict(overall=overall, by_year=annual, excluded=excluded, fits=len(audit))
    summary = dict(author='Jimmy', checks=checks, cases=results, origins=len(common),
                   validation_test_opened=False, point_in_time_verified=False)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2))
    inventory = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}
    (out / 'integrity.json').write_text(json.dumps(inventory, indent=2))
    return {k: dict(mape=v['overall']['ridge']['mape'], benchmark=v['overall']['benchmark']['mape'],
                    worst=v['overall']['ridge']['worst_ape'],
                    worst_decile=v['overall']['ridge']['mean_worst_decile_ape'],
                    years_improved=sum(y['ridge']['mape'] < y['benchmark']['mape'] for y in v['by_year'].values()),
                    fits=v['fits']) for k, v in results.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    print(json.dumps(run(parser.parse_args().output), indent=2))
