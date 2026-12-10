"""Isolated one-factor convex-loss research; no shared model approval implied."""
import argparse
import json
import platform
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd

from src.agent2.backtesting import build_examples, eligible_training
from src.agent2.data import close_time, digest
from src.agent2.metrics import summarise
from src.agent2.models import ReturnModel
from src.contributors.jimmy.jimmy_sp500_combined80_walkforward import SPLIT, load_development_partition
from src.contributors.jimmy.jimmy_sp500_factor_policy_training import CONFIG
from src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge import bootstrap

NAMES = ('no_change', 'ridge', 'ols', 'mape_lad', 'huber1', 'huber0')


def median(v, w):
    order = np.argsort(v, kind='stable')
    return float(v[order][np.searchsorted(np.cumsum(w[order]), w.sum()/2)])


def lad(z, y, w):
    """Convex 1D slope profile; intercept is exact weighted median.

    Bracket expansion then golden-section contraction; no derivative at kinks.
    Global objective-gap bound is Lipschitz constant times bracket width.
    Restricted to one factor deliberately, not a generic multivariate solver.
    """
    def profile(b):
        a = median(y-b*z, w)
        return float(w @ np.abs(y-a-b*z)), a
    bound = 1.0
    for expansion in range(21):
        if profile(-bound)[0] > profile(0)[0] and profile(bound)[0] > profile(0)[0]:
            break
        if np.ptp(z) == 0:
            return median(y, w), 0., dict(iterations=0, objective_gap_bound=0.)
        bound *= 2
    else:
        raise ValueError('LAD failed to bracket optimum')
    lo, hi = -bound, bound
    ratio = (np.sqrt(5)-1)/2
    c, d = hi-ratio*(hi-lo), lo+ratio*(hi-lo)
    fc, fd = profile(c)[0], profile(d)[0]
    for iteration in range(160):
        if (hi-lo)*float(w @ np.abs(z)) <= 1e-11:
            break
        if fc <= fd:
            hi, d, fd = d, c, fc
            c = hi-ratio*(hi-lo); fc = profile(c)[0]
        else:
            lo, c, fc = c, d, fd
            d = lo+ratio*(hi-lo); fd = profile(d)[0]
    else:
        raise ValueError('LAD convergence limit')
    b = (lo+hi)/2
    loss, a = profile(b)
    if loss > profile(0)[0]+1e-10:
        raise ValueError('LAD worse than constant weighted median')
    return a, b, dict(iterations=iteration, objective=loss,
                     objective_gap_bound=(hi-lo)*float(w @ np.abs(z)))


def huber(z, y, alpha, delta=.01):
    """Fixed 1% return threshold, NOT sklearn's jointly estimated scale model.

    Objective sum rho_delta(y-a-b*z) + alpha*b*b/2. IRLS with
    exact normal equations, objective monotonicity and gradient checks.
    """
    design = np.column_stack([np.ones(len(y)), z])
    penalty = np.diag([0., alpha])
    theta = np.linalg.lstsq(design, y, rcond=None)[0]
    def objective(t):
        r = np.abs(y-design@t)
        return float(np.where(r <= delta, .5*r*r, delta*(r-.5*delta)).sum()+.5*alpha*t[1]**2)
    for iteration in range(10000):
        r = y-design@theta
        gradient = -design.T@np.clip(r, -delta, delta)+penalty@theta
        if np.max(np.abs(gradient)) <= 1e-10:
            return *theta, dict(iterations=iteration, gradient_max=float(np.max(np.abs(gradient))), objective=objective(theta))
        weights = np.minimum(1., delta/np.maximum(np.abs(r), np.finfo(float).tiny))
        new = np.linalg.lstsq(design.T@(weights[:, None]*design)+penalty,
                              design.T@(weights*y), rcond=None)[0]
        if objective(new) > objective(theta)+1e-12:
            raise ValueError('Huber objective increased')
        theta = new
    raise ValueError('Huber convergence limit')


def fit(name, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.ndim != 2 or x.shape != (len(y), 1) or len(y) < 3:
        raise ValueError('One aligned factor and at least three labels required')
    if not np.isfinite(x).all() or not np.isfinite(y).all() or (y <= -1).any():
        raise ValueError('Finite inputs and positive realised price ratios required')
    if name in ('no_change', 'ridge', 'ols'):
        return ReturnModel(name, 1).fit(x, y).state()
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = ((x-mean)/scale)[:, 0]
    if name == 'mape_lad':
        a, b, audit = lad(z, y, 1/(1+y))
    elif name in ('huber1', 'huber0'):
        a, b, audit = huber(z, y, float(name[-1]))
    else:
        raise ValueError('Unknown candidate')
    return dict(model=name, mean=mean.tolist(), scale=scale.tolist(), coefficients=[float(b)], intercept=float(a), solver=audit)


def predict(state, x):
    return float(state['intercept'] + ((np.asarray(x)-state['mean'])/state['scale']) @ state['coefficients'])


def prepare(out):
    out.mkdir(parents=True, exist_ok=False)
    split = json.loads((SPLIT/'split_manifest.json').read_text())
    protocol = dict(author='Jimmy', run='2026-11-02-jimmy-sp500-absolute-huber-r11',
        exposed_development=True, independent_validation=False, final20_access=False,
        partitions={n: split['partitions'][n] for n in ('training', 'validation')},
        models=NAMES, mape_lad='sum abs(y-a-b*z)/(1+y), no penalty; weights from matured training labels only',
        huber='sum rho_delta(y-a-b*z)+alpha*b^2/2; delta=.01 return; alpha=1 primary, alpha=0 penalty control; fixed scale',
        preprocessing='Each fold unweighted training feature mean/std; intercept unpenalised',
        solver='NumPy convex profile LAD gap <=1e-11, bracket cap 21, contraction cap160; Huber IRLS max10000, gradient<=1e-10',
        scoring='Primary MAPE; RMSE, maxAPE, p95/p99 APE, count APE>5%, yearly and fixed calendar regimes diagnostics',
        gates='For EACH candidate vs unchanged: lower MAPE, block8 upper 95% paired mean-APE interval<0, maxAPE no worse. No automatic model selection.',
        uncertainty='2000 circular paired block resamples, seed20261101, blocks4/8/13; descriptive stationarity approximation, no multiplicity adjustment',
        regimes={'pre2020':['2015-01-01','2019-12-31'], '2020_2021':['2020-01-01','2021-12-31'], '2022_2023':['2022-01-01','2023-06-09']},
        factor='P_latest/P_5_sessions_earlier-1; fractional momentum',
        horizon='Friday noon UTC to following Friday official S&P price-index close; holiday targets excluded',
        policy='Expanding weekly refits, minimum52 matured labels, score2015-01-02 through2023-06-02',
        availability='Assume one hour after XNYS close; publication/finalisation/revisions NOT verified',
        failures='Retain failed origin for all models together, no silent omission; baseline equivalence check mandatory',
        script_sha256=digest(Path(__file__)), source_config_sha256=digest(CONFIG),
        environment=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, exchange_calendars=xcals.__version__),
        publication_authorised=False, model_approval=False)
    (out/'protocol.json').write_text(json.dumps(protocol, indent=2))
    (out/'protocol.sha256').write_text(digest(out/'protocol.json'))


def run(out):
    p = json.loads((out/'protocol.json').read_text())
    if digest(out/'protocol.json') != (out/'protocol.sha256').read_text() or digest(Path(__file__)) != p['script_sha256']:
        raise ValueError('Protocol or code changed after freeze')
    if (out/'results.json').exists() or (out/'access.json').exists():
        raise ValueError('Run already accessed; use distinct run root for replication')
    (out/'access.json').write_text(json.dumps(dict(at=str(pd.Timestamp.now(tz='UTC')), final20_opened=False)))
    frames, quality = [], {}
    for name in ('training', 'validation'):
        frame, quality[name] = load_development_partition(SPLIT, name, p['partitions'][name]); frames.append(frame)
    frame = pd.concat(frames, ignore_index=True)
    assert len(frame) == 3382 and frame.date.max() == '2023-06-09'
    assert frame.date.is_monotonic_increasing and not frame.date.duplicated().any()
    frame['event_time'] = [close_time(d, dict(calendar='XNYS')) for d in frame.date]
    frame['available_time'] = frame.event_time+pd.Timedelta(hours=1)
    sessions = xcals.get_calendar('XNYS', start=frame.date.min(), end=frame.date.max()).sessions
    frame['calendar_ordinal'] = frame.date.map({str(d.date()): i for i, d in enumerate(sessions)})
    cfg = json.loads(CONFIG.read_text())
    cfg['origins'] = [str(t) for t in pd.date_range('2010-01-15T12:00:00Z', frame.date.max()+'T12:00:00Z', freq='W-FRI')]
    examples, excluded = build_examples({'price': frame}, cfg)
    rows, audits, failures = [], [], []
    for e in examples:
        if e['origin'] < pd.Timestamp('2015-01-02T12:00:00Z'): continue
        train = eligible_training(examples, e['origin'], cfg['training'])
        if len(train) < 52: continue
        assert max(t['label_available_at'] for t in train) <= e['origin']
        assert e['target_time'] <= frame.event_time.max()
        assert all(pd.Timestamp(t) <= e['origin'] for t in e['feature_available_at'])
        try:
            states = {n: fit(n, [t['x'] for t in train], [t['y'] for t in train]) for n in NAMES}
            pending = []
            for n, state in states.items():
                f = e['base']*(1+predict(state, e['x']))
                if not np.isfinite(f) or f <= 0: raise ValueError('Invalid predicted price')
                pending.append(dict(origin=str(e['origin']), target_time=str(e['target_time']), model=n,
                    actual=e['actual'], base=e['base'], predicted=f, n_train=len(train)))
            audits.append(dict(origin=str(e['origin']), latest_label=str(max(t['label_available_at'] for t in train)),
                n_train=len(train), states=states))
            rows.extend(pending)
        except (ValueError, np.linalg.LinAlgError) as exc:
            failures.append(dict(origin=str(e['origin']), reason=str(exc)))
    predictions = pd.DataFrame(rows)
    metrics = summarise(predictions)
    intervals, gates, regimes = {}, {}, {}
    for name in NAMES:
        a = predictions[predictions.model == name].set_index('origin')
        ape = 100*abs(a.predicted-a.actual)/a.actual
        metrics[name]['ape_above5'] = int((ape > 5).sum())
        regimes[name] = {}
        for regime, (lo, hi) in p['regimes'].items():
            r = ape[(ape.index.str[:10] >= lo) & (ape.index.str[:10] <= hi)]
            regimes[name][regime] = dict(n=len(r), mape=float(r.mean()), maxape=float(r.max()))
        intervals[name] = {}
        for reference in ('no_change', 'ridge'):
            b = predictions[predictions.model == reference].set_index('origin')
            assert a.index.equals(b.index)
            delta = (ape-100*abs(b.predicted-b.actual)/b.actual).to_numpy()
            intervals[name][reference] = {str(k): bootstrap(delta, k) for k in (4, 8, 13)}
        gates[name] = dict(lower_mape=metrics[name]['mape'] < metrics['no_change']['mape'],
            interval_below_zero=intervals[name]['no_change']['8'][1] < 0,
            maximum_not_worse=metrics[name]['worst_ape'] <= metrics['no_change']['worst_ape'])
    old = pd.read_csv('data/research/jimmy/2026-11-02-sp500-combined80-walkforward-r05/predictions.csv')
    for name in ('no_change', 'ridge'):
        a = predictions[predictions.model == name].set_index('origin')
        b = old[old.model == name].set_index('origin')
        assert a.index.equals(b.index) and np.allclose(a.predicted, b.predicted, rtol=0, atol=1e-9)
    result = dict(author='Jimmy', rows=len(frame), origins=len(predictions)//len(NAMES), metrics=metrics,
        intervals=intervals, gates=gates, regimes=regimes, failures=failures, excluded=excluded,
        fit_audits=audits, quality=quality, baseline_reproduced=True, final20_opened=False, independent_validation=False)
    predictions.to_csv(out/'predictions.csv', index=False)
    (out/'results.json').write_text(json.dumps(result, indent=2))
    (out/'integrity.json').write_text(json.dumps({f.name: digest(f) for f in out.iterdir() if f.is_file()}, indent=2))
    print(json.dumps(dict(origins=result['origins'], failures=failures,
        metrics={n: {k: metrics[n][k] for k in ('mape','rmse','worst_ape','ape_above5')} for n in NAMES}, gates=gates), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'run'])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.output) if args.action == 'prepare' else run(args.output)
