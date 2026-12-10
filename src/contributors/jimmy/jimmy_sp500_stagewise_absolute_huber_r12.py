"""Jimmy r12: stagewise research, no test access or shared method registration."""
import argparse, json, platform
from pathlib import Path
import numpy as np
import pandas as pd
import exchange_calendars as xcals
from src.agent2.data import load_snapshot, digest, close_time
from src.agent2.backtesting import build_examples, eligible_training
from src.agent2.models import ReturnModel
from src.agent2.metrics import summarise
from src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation import bootstrap
CONFIG=Path('data/agent2/configs/jimmy/2026-10-27-sp500-momentum-training-r01/jimmy_sp500_momentum_training_expanding_r01.json')
SPLIT=Path('data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01')
NAMES=('no_change','ridge','mape_lad','huber1','huber0')
ROOT=Path('data/research/jimmy/2026-11-02-jimmy-sp500-stagewise-absolute-huber-r12')
def read(p): return json.loads(p.read_text())
def save(p,v):
    with p.open('x') as f: json.dump(v,f,indent=2)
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



def training():
    cfg=read(CONFIG)
    frame,quality=load_snapshot(cfg['datasets']['price'],cfg['access'],cfg['timing'])
    assert len(frame)==2536 and frame.date.max()=='2020-01-30'
    return cfg,frame,quality

def states_for(examples,cutoff):
    train=[e for e in examples if e['label_available_at']<=cutoff and e['origin']<cutoff]
    assert train and max(e['label_available_at'] for e in train)<=cutoff
    return {n:fit(n,[e['x'] for e in train],[e['y'] for e in train]) for n in NAMES},len(train)

def records(e,states):
    rows=[]
    for n,s in states.items():
        r=predict(s,e['x']); price=e['base']*(1+r)
        assert np.isfinite(price) and price>0
        assert np.isclose(100*abs(price-e['actual'])/e['actual'],100*abs(r-e['y'])/(1+e['y']),atol=1e-12)
        assert all(pd.Timestamp(t)<=e['origin'] for t in e['feature_available_at'])
        rows.append(dict(origin=str(e['origin']),target_time=str(e['target_time']),model=n,actual=e['actual'],base=e['base'],predicted=price))
    return rows

def report(rows):
    df=pd.DataFrame(rows); metrics=summarise(df); intervals={}; gates={}
    for n in NAMES:
        a=df[df.model==n].set_index('origin'); ape=100*abs(a.predicted-a.actual)/a.actual
        metrics[n]['ape_above5']=int((ape>5).sum()); intervals[n]={}
        for ref in ('no_change','ridge'):
            b=df[df.model==ref].set_index('origin'); assert a.index.equals(b.index)
            delta=(ape-100*abs(b.predicted-b.actual)/b.actual).to_numpy()
            intervals[n][ref]={str(k):bootstrap(delta,k) for k in (4,8,13)}
        gates[n]=dict(lower_mape=metrics[n]['mape']<metrics['no_change']['mape'],interval_below_zero=intervals[n]['no_change']['8'][1]<0,maximum_not_worse=metrics[n]['worst_ape']<=metrics['no_change']['worst_ape'])
    return df,dict(metrics=metrics,intervals=intervals,gates=gates,origins=len(df)//len(NAMES),test_opened=False)

def prepare():
    ROOT.mkdir(parents=True,exist_ok=False)
    cfg,frame,q=training()
    protocol=dict(author='Jimmy',run='r12',models=NAMES,training_policy='expanding; min52 matured labels; original 2015-01-02 onward origins',
        absolute='sum abs(y-a-b*z)/(1+y), no regularisation; convex profile solver gap<=1e-11',
        huber='sum rho_.01(y-a-b*z)+alpha*b*b/2; rho=.5*r*r inside .01 else .01*(abs(r)-.005); alpha1 primary, alpha0 control; fixed return scale, NOT sklearn estimated scale',
        solver='LAD bracket21 contractions160; Huber IRLS10000 max gradient1e-10; fail rather than tune',
        preprocessing='unweighted feature mean/population std fitted only on eligible training; frozen validation',
        score='MAPE primary, RMSE/index points, max APE, >5% count, yearly stability',
        gates='each vs unchanged lower MAPE, block8 upper95 CI<0, maxAPE no worse; failed gates remain failed',
        uncertainty='paired circular blocks4/8/13,2000 draws,seed20261101; exploratory stationarity assumption, no multiplicity adjustment',
        freeze='2020-01-30T23:59:59Z; matured training labels only; frozen validation2020-01-31..2023-06-02',
        exposure='All historical partitions previously examined; interrupted r11 pooled attempt preserved; no outputs/state reused; no pristine holdout claim',
        availability='assumed1hour after XNYS close; historical publication/finalisation/revisions unverified',
        script_sha256=digest(Path(__file__)),config_sha256=digest(CONFIG),training_quality=q,
        code_hashes={str(p):digest(p) for p in [Path('src/agent2/data.py'),Path('src/agent2/backtesting.py'),Path('src/agent2/factors.py'),Path('src/agent2/models.py'),Path('src/agent2/metrics.py')]},
        environment=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,exchange_calendars=xcals.__version__),test_access=False,publication=False,approval=False)
    save(ROOT/'protocol.json',protocol); (ROOT/'protocol.sha256').write_text(digest(ROOT/'protocol.json'))
    print('r12 protocol saved; only training loaded')

def checked():
    p=read(ROOT/'protocol.json'); assert digest(ROOT/'protocol.json')==(ROOT/'protocol.sha256').read_text()
    assert digest(Path(__file__))==p['script_sha256']
    assert digest(CONFIG)==p['config_sha256']
    assert all(digest(Path(k))==v for k,v in p['code_hashes'].items())
    return p

def train_stage():
    checked(); cfg,frame,q=training(); examples,excluded=build_examples({'price':frame},cfg)
    rows=[]; audits=[]
    for e in examples:
        if e['origin']<pd.Timestamp(cfg['evaluation']['start']): continue
        train=eligible_training(examples,e['origin'],cfg['training'])
        if len(train)<52: continue
        states,count=states_for(train,e['origin'])
        rows+=records(e,states); audits.append(dict(origin=str(e['origin']),n=count,latest_label=str(max(t['label_available_at'] for t in train)),states=states))
    df,result=report(rows)
    assert result['origins']==256
    assert abs(result['metrics']['no_change']['mape']-1.433840548)<1e-8
    assert abs(result['metrics']['ridge']['mape']-1.410402181)<1e-8
    result.update(excluded=excluded,fit_audits=audits,failures=[],original_benchmark_reproduced=True)
    df.to_csv(ROOT/'training_predictions.csv',index=False); save(ROOT/'training_results.json',result)
    states,count=states_for(examples,pd.Timestamp('2020-01-30T23:59:59Z'))
    save(ROOT/'frozen_training_states.json',dict(states=states,n=count,latest_label=str(max(e['label_available_at'] for e in examples if e['label_available_at']<=pd.Timestamp('2020-01-30T23:59:59Z')))))
    save(ROOT/'training_complete.json',dict(results_sha256=digest(ROOT/'training_results.json'),states_sha256=digest(ROOT/'frozen_training_states.json')))
    print(json.dumps({n:result['metrics'][n]['mape'] for n in NAMES}))

def validation_frame():
    # Only called by the separate validation/refit stages after training completion.
    marker=read(ROOT/'training_complete.json')
    assert digest(ROOT/'training_results.json')==marker['results_sha256']
    assert digest(ROOT/'frozen_training_states.json')==marker['states_sha256']
    cfg,train,q=training(); meta=read(SPLIT/'split_manifest.json')['partitions']['validation']
    csv=SPLIT/meta['csv']; assert csv.parent.name=='validation'
    assert digest(csv)==meta['csv_sha256'] and digest(csv.parent/'manifest.json')==meta['manifest_sha256']
    v=pd.read_csv(csv)
    assert len(v)==846 and v.date.min()=='2020-01-31' and v.date.max()=='2023-06-09'
    assert v.value.notna().all() and (v.value>0).all() and v.available_at.isna().all()
    assert v.unit.eq('index_points').all() and v.dataset_id.eq('sp500_price').all() and v.source.eq('yahoo').all()
    v['event_time']=[close_time(d,dict(calendar='XNYS')) for d in v.date]
    v['available_time']=v.event_time+pd.Timedelta(hours=1)
    frame=pd.concat([train,v],ignore_index=True)
    assert frame.date.is_monotonic_increasing and not frame.date.duplicated().any()
    sessions=xcals.get_calendar('XNYS',start=frame.date.min(),end=frame.date.max()).sessions
    assert set(frame.date)=={str(d.date()) for d in sessions}
    frame['calendar_ordinal']=frame.date.map({str(d.date()):i for i,d in enumerate(sessions)})
    return cfg,frame,meta

def validate_stage():
    checked(); assert (ROOT/'training_complete.json').exists()
    save(ROOT/'validation_access.json',dict(stage='separate frozen validation',at=str(pd.Timestamp.now(tz='UTC')),test_opened=False))
    cfg,frame,meta=validation_frame(); frozen=read(ROOT/'frozen_training_states.json')['states']
    cfg['origins']=[str(t) for t in pd.date_range('2020-01-31T12:00:00Z','2023-06-02T12:00:00Z',freq='W-FRI')]
    examples,excluded=build_examples({'price':frame},cfg)
    rows=[r for e in examples for r in records(e,frozen)]
    df,result=report(rows); result.update(excluded=excluded,validation_csv_sha256=meta['csv_sha256'],frozen_states_sha256=digest(ROOT/'frozen_training_states.json'),fit_performed=False,independent_holdout=False,failures=[])
    df.to_csv(ROOT/'validation_predictions.csv',index=False); save(ROOT/'validation_results.json',result)
    print(json.dumps({n:result['metrics'][n]['mape'] for n in NAMES}))

def refit_stage():
    checked(); assert (ROOT/'validation_results.json').exists()
    cfg,frame,meta=validation_frame()
    cfg['origins']=[str(t) for t in pd.date_range('2010-01-15T12:00:00Z','2023-06-02T12:00:00Z',freq='W-FRI')]
    examples,excluded=build_examples({'price':frame},cfg)
    states,count=states_for(examples,pd.Timestamp('2023-06-09T23:59:59Z'))
    save(ROOT/'combined_development_refit.json',dict(label='combined development refit; not independent evaluation',states=states,n=count,rows=len(frame),latest_label=str(max(e['label_available_at'] for e in examples)),settings_unchanged=True,test_opened=False,excluded=excluded))
    save(ROOT/'integrity.json',{p.name:digest(p) for p in ROOT.iterdir() if p.is_file()})
    print('combined development refit saved; no evaluation or model decision')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('stage',choices=['prepare','training','validation','refit']); args=parser.parse_args()
    {'prepare':prepare,'training':train_stage,'validation':validate_stage,'refit':refit_stage}[args.stage]()
