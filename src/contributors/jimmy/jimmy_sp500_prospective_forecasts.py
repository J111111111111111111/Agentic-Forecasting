"""Local scheduled S&P research forecasts; horizon-specific fits and audit ledger."""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import exchange_calendars as xcals

from src.agent1.validation import validate
from src.agent2.data import digest, close_time
from src.agent2.metrics import summarise
from src.contributors.jimmy.jimmy_sp500_combined80_walkforward import SPLIT,load_development_partition
from src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 import fit,predict
from src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge import fit_weighted

ROOT=Path('data/prospective/jimmy/sp500-daily-research-v1')
MODELS=('no_change','ridge','mape_lad','huber1','weighted91','weighted182')
HORIZONS=('next_trading_day','seven_calendar_days')


def write(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)


def calendar(start,end):
    return xcals.get_calendar('XNYS',start=str(pd.Timestamp(start).date()),end=str(pd.Timestamp(end).date()))


def target_day(cal,day,horizon):
    day=pd.Timestamp(day).normalize().tz_localize(None)
    if horizon=='next_trading_day':
        return str(cal.next_session(day).date())
    if horizon!='seven_calendar_days':raise ValueError('Unknown horizon')
    target=day+pd.Timedelta(days=7)
    return str(cal.date_to_session(target,direction='previous').date())


def prepare_frame(raw):
    f=raw.copy()
    if f.empty or not f.date.is_monotonic_increasing or f.date.duplicated().any():raise ValueError('Chronological unique data required')
    if not (f.source.eq('yahoo').all() and f.unit.eq('index_points').all() and f.dataset_id.eq('sp500_price').all()):
        raise ValueError('Exact S&P price-index rows required')
    if not np.isfinite(f.value.to_numpy(float)).all() or (f.value<=0).any():raise ValueError('Finite positive prices required')
    f['event_time']=[close_time(d,dict(calendar='XNYS')) for d in f.date]
    f['available_time']=f.event_time+pd.Timedelta(hours=1)
    cal=calendar(f.date.iloc[0],pd.Timestamp(f.date.iloc[-1])+pd.Timedelta(days=370))
    sessions=cal.sessions_in_range(f.date.iloc[0],f.date.iloc[-1])
    if set(f.date)!={str(d.date()) for d in sessions}:raise ValueError('Missing exchange sessions')
    f['momentum']=f.value/f.value.shift(5)-1
    return f,cal


def examples(f,cal,horizon):
    by_date={r.date:r for r in f.itertuples()};out=[]
    for row in f.iloc[5:].itertuples():
        target=by_date.get(target_day(cal,row.date,horizon))
        if target is None:continue
        # After-close research origin; latest daily close is assumed released.
        origin=row.event_time+pd.Timedelta(minutes=75)
        out.append(dict(origin=origin,label_available_at=target.available_time,x=[float(row.momentum)],
                        y=float(target.value/row.value-1),base=float(row.value),actual=float(target.value),target_day=target.date))
    return out


def fit_states(data,cutoff):
    eligible=[e for e in data if e['origin']<cutoff and e['label_available_at']<=cutoff]
    if len(eligible)<100:raise ValueError('At least 100 matured labels required')
    states={name:fit(name,[e['x'] for e in eligible],[e['y'] for e in eligible]) for name in MODELS[:4]}
    recent=[e for e in eligible if e['origin']>=cutoff-pd.DateOffset(years=2)]
    if len(recent)<100:raise ValueError('Insufficient two-year history')
    ages=[(cutoff-e['label_available_at']).total_seconds()/86400 for e in recent]
    for name,half in [('weighted91',91),('weighted182',182)]:
        states[name]=fit_weighted([e['x'] for e in recent],[e['y'] for e in recent],ages,half,1)
    return dict(states=states,n=len(eligible),recent_n=len(recent),cutoff=str(cutoff),
                latest_label_available=str(max(e['label_available_at'] for e in eligible)))


def setup():
    ROOT.mkdir(parents=True,exist_ok=True)
    folder=ROOT/'setup';folder.mkdir(exist_ok=False)
    split=json.loads((SPLIT/'split_manifest.json').read_text())
    write(folder/'protocol.json',dict(author='Jimmy',models=MODELS,horizons=HORIZONS,
          methodology='Fit training60, frozen separate validation20, then refit80; prospective refits are separately labelled',
          factors='Five-session fractional momentum',source='Yahoo ^GSPC index points via Agent1',
          timing='One hour after exchange close assumed; historical publication/revisions unknown',
          exposure='Historical data already examined; new future forecasts logged before outcomes',
          seven_day_holiday_policy='Previous exchange session on or before requested date',
          coefficient_policy='Fixed settings; refit latest completed history for prospective research only',
          publication=False,submitted_forecast=False,script_sha256=digest(Path(__file__))))
    raw,_=load_development_partition(SPLIT,'training',split['partitions']['training'])
    train,cal=prepare_frame(raw);cutoff=train.available_time.max()+pd.Timedelta(minutes=15)
    frozen={h:fit_states(examples(train,cal,h),cutoff) for h in HORIZONS}
    write(folder/'training_states.json',frozen)
    # No validation CSV is opened before training states have been saved.
    write(folder/'validation_access.json',dict(after_training_states_sha256=digest(folder/'training_states.json'),authorised=True))
    val,_=load_development_partition(SPLIT,'validation',split['partitions']['validation'])
    combined,cal=prepare_frame(pd.concat([raw,val],ignore_index=True))
    results={}
    for horizon in HORIZONS:
        rows=[]
        for e in examples(combined,cal,horizon):
            if e['origin']<=cutoff or not split['partitions']['validation']['start']<=e['target_day']<=split['partitions']['validation']['end']:continue
            for name,state in frozen[horizon]['states'].items():
                forecast=e['base']*(1+predict(state,e['x']))
                if not np.isfinite(forecast) or forecast<=0:raise ValueError('Invalid validation forecast')
                rows.append(dict(origin=str(e['origin']),model=name,actual=e['actual'],predicted=forecast))
        results[horizon]=dict(metrics=summarise(pd.DataFrame(rows)),origins=len(rows)//len(MODELS),
                              frozen_states=True,independent_holdout=False)
    write(folder/'separate_validation.json',results)
    cutoff80=combined.available_time.max()+pd.Timedelta(minutes=15)
    refit={h:fit_states(examples(combined,cal,h),cutoff80) for h in HORIZONS}
    write(folder/'combined80_states.json',refit)
    write(folder/'complete.json',dict(training_then_separate_validation_then_refit80=True,test_opened=False,
          stage_hashes={p.name:digest(p) for p in folder.iterdir() if p.is_file()},settings_selected_by_validation=False))
    print(json.dumps(dict(status='horizon_specific_setup_complete',validation=results,test_opened=False),indent=2))


def live(policy):
    if not (ROOT/'setup/complete.json').exists():raise ValueError('Complete staged horizon setup first')
    now=pd.Timestamp.now(tz='UTC');day=now.tz_convert('Europe/London').date()
    cal=calendar('2010-01-01',now+pd.Timedelta(days=370))
    if not cal.is_session(str(day)):
        print(json.dumps(dict(status='no_exchange_session',date=str(day))));return
    if now<cal.session_close(str(day))+pd.Timedelta(hours=1):
        raise ValueError('Wait until at least one hour after today exchange close')
    run=ROOT/'runs'/now.strftime('%Y%m%dT%H%M%SZ');run.mkdir(parents=True,exist_ok=False)
    command=[sys.executable,'-m','src.agent1.cli','--root',str(run/'acquisition'),'fetch','sp500_price',
             '--start','2010-01-01','--end',str(day),'--cutoff',now.isoformat()]
    # Daily cutoff conservatively excludes same-day bars; inspect the actual
    # completed close below under this after-close research protocol separately.
    command=command[:-2]
    result=subprocess.run(command,text=True,capture_output=True)
    if result.returncode:
        write(run/'failure.json',dict(stage='Agent1 acquisition',returncode=result.returncode,
              reason='Provider failed; no forecast fabricated',time=str(now)))
        raise ValueError('Agent1 acquisition failed; inspect credential-safe local diagnostic')
    artifact=Path(json.loads(result.stdout)['artifact_directory'])
    meta=json.loads((artifact/'manifest.json').read_text());quality=json.loads((artifact/'quality.json').read_text())
    if digest(artifact/'data.csv')!=meta['csv_sha256']:raise ValueError('Source hash mismatch')
    if any(bool(v) for v in quality['issues'].values()):raise ValueError('Numeric/calendar quality issues require review')
    raw=pd.read_csv(artifact/'data.csv');frame,cal=prepare_frame(raw)
    if frame.date.iloc[-1]!=str(day):raise ValueError('Latest completed close missing; do not reuse a stale bar silently')
    inference=frame.iloc[-1];output=[];fit_audit={}
    for horizon in HORIZONS:
        if policy=='latest':
            bundle=fit_states(examples(frame,cal,horizon),now)
        else:bundle=json.loads((ROOT/'setup/combined80_states.json').read_text())[horizon]
        fit_audit[horizon]=bundle
        target=target_day(cal,day,horizon)
        for name,state in bundle['states'].items():
            estimate=float(inference.value)*(1+predict(state,[float(inference.momentum)]))
            if not np.isfinite(estimate) or estimate<=0:raise ValueError('Invalid research forecast')
            output.append(dict(model=name,horizon=horizon,origin=str(now),baseline_date=str(day),baseline=float(inference.value),
                          target_date=target,target_time=str(cal.session_close(target)),prediction=estimate,unit='index_points',
                          requested_calendar_date=str(day+pd.Timedelta(days=7)) if horizon=='seven_calendar_days' else None))
    issued=pd.Timestamp.now(tz='UTC')
    for row in output:row['origin']=str(issued)
    write(run/'forecast.json',dict(author='Jimmy',research_only=True,coefficient_policy=policy,
          source_csv_sha256=meta['csv_sha256'],source_manifest_sha256=digest(artifact/'manifest.json'),
          source_retrieved_at=meta['retrieved_at'],origin='Forecasts issued after acquisition',
          asof=str(issued),fit_information_boundary=str(now),forecasts=output,fit_audit=fit_audit,
          historical_publication_revisions_verified=False,submitted_forecast=False,publication=False))
    # Observe outcomes of earlier frozen forecast files without changing them.
    by_day=dict(zip(frame.date,frame.value));scores=[]
    for old in sorted((ROOT/'runs').glob('*/forecast.json')):
        for row in json.loads(old.read_text())['forecasts']:
            if row['target_date'] in by_day and row['target_date']<=str(day):
                actual=float(by_day[row['target_date']]);scores.append(dict(source=str(old.relative_to(ROOT)),model=row['model'],
                    horizon=row['horizon'],target_date=row['target_date'],actual=actual,
                    ape=100*abs(row['prediction']-actual)/actual,actual_source_sha256=meta['csv_sha256']))
    write(run/'observed_outcomes.json',dict(scores=scores,source_revision_risk='Current history; each scoring source hash preserved'))
    print(json.dumps(dict(artifact_directory=str(run),forecasts=output,scored_outcomes=len(scores)),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['setup','live'])
    parser.add_argument('--fit-policy',choices=['latest','frozen80'],default='latest');args=parser.parse_args()
    setup() if args.action=='setup' else live(args.fit_policy)
