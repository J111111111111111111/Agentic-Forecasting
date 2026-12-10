"""Two-year chronological 60/20/20 weighted-Ridge research; stagewise records."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import exchange_calendars as xcals

from src.agent1.validation import validate
from src.agent2.data import close_time, digest
from src.agent2.backtesting import build_examples
from src.agent2.metrics import summarise

ROOT=Path('data/research/jimmy/2026-11-02-sp500-recent-weighted-r09')
OLD=Path('data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01')
CASES={'uniform':None,'weighted91':91,'weighted182':182}


def bootstrap(delta, block, repetitions=2000):
    """Seeded circular-block paired mean interval; descriptive, not a skill proof."""
    delta=np.asarray(delta,float)
    if delta.ndim!=1 or len(delta)<2 or not np.isfinite(delta).all():
        raise ValueError('Finite paired error differences required')
    if not isinstance(block,int) or block<1 or repetitions<1:
        raise ValueError('Positive block and repetition counts required')
    rng=np.random.default_rng(20261101);n=len(delta)
    starts=rng.integers(n,size=(repetitions,(n+block-1)//block))
    indices=((starts[...,None]+np.arange(block))%n).reshape(repetitions,-1)[:,:n]
    return np.quantile(delta[indices].mean(axis=1),[.025,.975]).tolist()


def write(path,value):
    with path.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2)


def fit_weighted(x,y,ages,half_life,alpha=1):
    x,y,ages=np.asarray(x,float),np.asarray(y,float),np.asarray(ages,float)
    if x.ndim!=2 or len(x)!=len(y) or len(ages)!=len(y) or len(y)<3:
        raise ValueError('Aligned nonempty training arrays required')
    if not all(np.isfinite(a).all() for a in (x,y,ages)) or (ages<0).any():
        raise ValueError('Finite inputs and nonnegative ages required')
    if half_life is not None and (not np.isfinite(half_life) or half_life<=0):
        raise ValueError('Positive half-life required')
    if not np.isfinite(alpha) or alpha<0:raise ValueError('Nonnegative alpha required')
    w=np.ones(len(y)) if half_life is None else np.exp2(-ages/half_life)
    if w.sum()<=0:raise ValueError('Weights underflow')
    w=w/w.sum()*len(y)  # fixed total weight keeps Ridge penalty convention comparable
    mean=np.average(x,axis=0,weights=w)
    scale=np.sqrt(np.average((x-mean)**2,axis=0,weights=w));scale[scale==0]=1
    intercept=float(np.average(y,weights=w));z=(x-mean)/scale
    coef=np.linalg.solve(z.T@(w[:,None]*z)+alpha*np.eye(x.shape[1]),z.T@(w*(y-intercept)))
    return dict(mean=mean.tolist(),scale=scale.tolist(),coefficients=coef.tolist(),intercept=intercept,
                half_life_days=half_life,alpha=alpha,n_train=len(y),effective_n=float(w.sum()**2/(w@w)))


def predict(state,x):
    return state['intercept']+float(((np.asarray(x)-state['mean'])/state['scale'])@state['coefficients'])


def eligible(examples,origin):
    lower=origin-pd.DateOffset(years=2)
    return [e for e in examples if lower<=e['origin']<origin and e['label_available_at']<=origin]


def states_at(examples,origin):
    train=eligible(examples,origin)
    if len(train)<26:raise ValueError('At least 26 matured weekly examples required')
    ages=[(origin-e['label_available_at']).total_seconds()/86400 for e in train]
    states={name:fit_weighted([e['x'] for e in train],[e['y'] for e in train],ages,half)
            for name,half in CASES.items()}
    return states,dict(cutoff=str(origin),latest_label=str(max(e['label_available_at'] for e in train)),
                       earliest_origin=str(min(e['origin'] for e in train)),n=len(train))


def partition():
    ROOT.mkdir(parents=True,exist_ok=False)
    original=json.loads((OLD/'split_manifest.json').read_text())['partitions']['test']
    path=OLD/original['csv'];assert digest(path)==original['csv_sha256']
    meta_path=path.parent/'manifest.json';assert digest(meta_path)==original['manifest_sha256']
    meta=json.loads(meta_path.read_text())
    raw=path.read_bytes().splitlines(keepends=True);header=raw[0]
    date_index=header.rstrip(b'\r\n').split(b',').index(b'date')
    # Only date fields inspected for extraction/repartitioning; row bytes unchanged.
    selected=[];dates=[]
    for line in raw[1:]:
        day=line.rstrip(b'\r\n').split(b',')[date_index].decode('ascii')
        if '2024-10-24'<=day<='2026-10-23':selected.append(line);dates.append(day)
    assert dates and dates==sorted(set(dates))
    n=len(dates);parts={}
    for name,a,b in [('training',0,n*3//5),('validation',n*3//5,n*4//5),('test',n*4//5,n)]:
        folder=ROOT/'partitions'/name;folder.mkdir(parents=True)
        payload=header+b''.join(selected[a:b]);(folder/'data.csv').write_bytes(payload)
        manifest=dict(dataset_id=meta['dataset_id'],spec=meta['spec'],rows=b-a,observation_start=dates[a],
                      observation_end=dates[b-1],csv_sha256=hashlib.sha256(payload).hexdigest(),
                      source_parent_sha256=original['csv_sha256'],historical_availability='unverified',previously_exposed=True)
        write(folder/'manifest.json',manifest)
        parts[name]=dict(start=dates[a],end=dates[b-1],rows=b-a,csv_sha256=manifest['csv_sha256'],manifest_sha256=digest(folder/'manifest.json'))
    assert header+b''.join(selected)==header+b''.join((ROOT/'partitions'/name/'data.csv').read_bytes()[len(header):] for name in parts)
    protocol=dict(author='Jimmy',date='2026-11-02',requested_window=['2024-10-24','2026-10-23'],rows=n,
                  partitions=parts,split='Chronological floor(.6N), floor(.8N), N; no shuffle',
                  cases=CASES,primary='weighted91',alpha=1,min_matured_weekly_examples=26,
                  window='At most two calendar years of earlier forecast origins; observed labels must mature by fit time',
                  weights='2^(-age_in_calendar_days/half_life); age since label availability; normalised to sum n',
                  preprocessing='Weighted feature mean/variance and weighted response intercept; intercept unpenalised',
                  factor='Five-session fractional momentum; fixed across all cases',
                  horizon='Friday noon UTC to following Friday official S&P price-index close',
                  stage_policy='Training walk-forward; freeze60 then validation; same settings refit80 then test, regardless of validation outcome; no tuning',
                  authorisation='User explicitly authorised stages from start to end; record all failures without asking again',
                  acceptance=['Primary MAPE below no-change','Upper paired block8 95% interval below zero','Maximum APE no worse'],
                  timing='Assumed one hour after XNYS close; historical publication/revisions unverified',
                  exposure='All dates overlap an already examined former test; no partition is a fresh independent holdout',
                  group_approved=False,publication_authorised=False,script_sha256=digest(Path(__file__)))
    write(ROOT/'protocol.json',protocol);(ROOT/'protocol.sha256').write_text(digest(ROOT/'protocol.json'))
    print(json.dumps(dict(rows=n,partitions=parts),indent=2))


def load_frame(names):
    p=json.loads((ROOT/'protocol.json').read_text());frames=[]
    for name in names:
        entry=p['partitions'][name];folder=ROOT/'partitions'/name
        assert digest(folder/'data.csv')==entry['csv_sha256'] and digest(folder/'manifest.json')==entry['manifest_sha256']
        frame=pd.read_csv(folder/'data.csv');meta=json.loads((folder/'manifest.json').read_text())
        q=validate(frame,meta['spec'],entry['start'],entry['end'])
        if q['requires_review']:raise ValueError('Numeric/calendar quality requires review')
        assert frame.available_at.isna().all() and frame.unit.eq('index_points').all() and frame.source.eq('yahoo').all()
        frames.append(frame)
    f=pd.concat(frames,ignore_index=True)
    assert f.date.is_monotonic_increasing and not f.date.duplicated().any()
    f['event_time']=[close_time(d,dict(calendar='XNYS')) for d in f.date]
    f['available_time']=f.event_time+pd.Timedelta(hours=1)
    sessions=xcals.get_calendar('XNYS',start=f.date.min(),end=f.date.max()).sessions
    ordinal={str(d.date()):i for i,d in enumerate(sessions)};f['calendar_ordinal']=f.date.map(ordinal)
    return f


def examples_for(frame):
    cfg=dict(price_dataset='price',market=dict(calendar='XNYS'),horizon_days=7,max_price_staleness_days=7,
             factors=[dict(dataset='price',kind='momentum',lookback=5)],
             origins=[str(t) for t in pd.date_range(frame.date.min()+'T12:00:00Z',frame.date.max()+'T12:00:00Z',freq='W-FRI')])
    return build_examples({'price':frame},cfg)


def stage(name):
    assert digest(ROOT/'protocol.json')==(ROOT/'protocol.sha256').read_text()
    out=ROOT/name;out.mkdir(exist_ok=False)
    names={'training':['training'],'validation':['training','validation'],'test':['training','validation','test']}[name]
    if name!='training':
        assert (ROOT/('training' if name=='validation' else 'validation')/'results.json').exists()
    write(out/'access.json',dict(stage=name,time=str(pd.Timestamp.now(tz='UTC')),explicitly_authorised=True))
    frame=load_frame(names);examples,excluded=examples_for(frame)
    protocol=json.loads((ROOT/'protocol.json').read_text())
    entry=protocol['partitions'][name];rows=[];audits=[];frozen=None;freeze_cutoff=None
    if name!='training':
        development=frame[frame.date<entry['start']]
        prior_examples,_=examples_for(development)
        freeze_cutoff=development.available_time.max()
        frozen,audit=states_at(prior_examples,freeze_cutoff);audits.append(dict(states=frozen,**audit))
    for e in examples:
        if name!='training' and (e['origin']<=freeze_cutoff or not entry['start']<=str(e['target_time'].date())<=entry['end']):continue
        if name=='training':
            if len(eligible(examples,e['origin']))<26:continue
            states,audit=states_at(examples,e['origin']);audits.append(dict(states=states,**audit))
        else:states=frozen
        assert all(pd.Timestamp(t)<=e['origin'] for t in e['feature_available_at'])
        assert str(e['target_time'].date())<=entry['end']
        for model in ['no_change']+list(CASES):
            forecast=e['base'] if model=='no_change' else e['base']*(1+predict(states[model],e['x']))
            assert np.isfinite(forecast) and forecast>0
            rows.append(dict(origin=str(e['origin']),target_time=str(e['target_time']),model=model,actual=e['actual'],predicted=forecast,base=e['base']))
    predictions=pd.DataFrame(rows)
    if predictions.empty:raise ValueError('No eligible forecasts')
    metrics=summarise(predictions)
    r=predictions[predictions.model=='weighted91'].set_index('origin');b=predictions[predictions.model=='no_change'].set_index('origin')
    assert r.index.equals(b.index)
    delta=(100*abs(r.predicted-r.actual)/r.actual-100*abs(b.predicted-b.actual)/b.actual).to_numpy()
    ci={str(block):bootstrap(delta,block) for block in (4,8,13)}
    gates=dict(lower_mape=metrics['weighted91']['mape']<metrics['no_change']['mape'],interval_below_zero=ci['8'][1]<0,
               maximum_not_worse=metrics['weighted91']['worst_ape']<=metrics['no_change']['worst_ape'])
    result=dict(author='Jimmy',stage=name,origins=len(r),first_origin=r.index.min(),last_origin=r.index.max(),metrics=metrics,
                intervals=ci,gates=gates,passes_all=all(gates.values()),exclusions=excluded,fit_audits=audits,
                previously_exposed=True,independent_holdout=False,settings_tuned_on_validation=False)
    predictions.to_csv(out/'predictions.csv',index=False);write(out/'results.json',result)
    # For a future validation run the training-end state is saved explicitly.
    if name=='training':
        state,audit=states_at(examples,frame.available_time.max());write(out/'end_states.json',dict(states=state,**audit))
    write(out/'integrity.json',{p.name:digest(p) for p in out.iterdir() if p.is_file()})
    print(json.dumps(dict(stage=name,origins=len(r),metrics={n:{k:v[k] for k in ('mape','worst_ape','rmse')} for n,v in metrics.items()},
                         gates=gates,interval=ci['8']),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['partition','training','validation','test'])
    p.add_argument('--root',type=Path,default=ROOT,help='New research output root; existing stages are never overwritten')
    p.add_argument('--source-split',type=Path,default=OLD,help='Existing saved source split root; no network acquisition')
    a=p.parse_args();ROOT=a.root;OLD=a.source_split
    partition() if a.action=='partition' else stage(a.action)
