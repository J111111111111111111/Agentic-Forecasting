"""Jimmy r19: offline, staged minute-proxy versus daily-source replication.

No old partitions/outcome bundles are read. prepare freezes rules before extraction;
training fits; validation/test only consume saved training states. No 80% refit.
"""
import argparse
import csv
import hashlib
import io
import json
import platform
import re
import zipfile
from decimal import Decimal, localcontext
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd

from src.agent2.backtesting import build_examples, eligible_training
from src.agent2.data import close_time, digest
from src.agent2.metrics import accuracy
from src.agent2.models import ReturnModel
from src.contributors.jimmy.jimmy_sp500_stagewise_absolute_huber_r12 import fit as robust_fit
from src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge import fit_weighted

ROOT = Path('data/research/jimmy/2026-11-03-jimmy-sp500-minute-model-study-r19')
ARCHIVE = Path('shared_data/2026-11-03-jimmy-user-supplied-minute-indices/1分钟.zip')
DAILY = Path('shared_data/2026-10-25/sp500_price/data.csv')
SOURCES = ('minute_session_last', 'minute_preclose', 'yahoo_matched')
FEATURES = {'m5': [('momentum', 5)], 'm20': [('momentum', 20)],
            'm5v20': [('momentum', 5), ('volatility', 20)]}
# name, factor, fitting family, minimum, window, frozen at first eligible training origin
CANDIDATES = [
    ('no_change', 'm5', 'no_change', 52, 'expanding', False),
    ('ols', 'm5', 'ols', 52, 'expanding', False),
    ('ols_rolling156', 'm5', 'ols', 52, 'rolling', False),
    ('ridge', 'm5', 'ridge', 52, 'expanding', False),
    ('ridge_alpha10', 'm5', 'ridge10', 52, 'expanding', False),
    ('ridge_rolling156', 'm5', 'ridge', 52, 'rolling', False),
    ('mape_lad', 'm5', 'mape_lad', 52, 'expanding', False),
    ('huber1', 'm5', 'huber1', 52, 'expanding', False),
    ('huber0', 'm5', 'huber0', 52, 'expanding', False),
    ('ridge_m5_frozen', 'm5', 'ridge', 52, 'expanding', True),
    ('ridge_m20_refit', 'm20', 'ridge', 52, 'expanding', False),
    ('ridge_m20_frozen', 'm20', 'ridge', 52, 'expanding', True),
    ('ridge_m5v20_refit', 'm5v20', 'ridge', 52, 'expanding', False),
    ('ridge_m5v20_frozen', 'm5v20', 'ridge', 52, 'expanding', True),
    ('ridge_m5_frozen_shrink50', 'm5', 'ridge', 52, 'expanding', True),
    ('ridge_uniform2y', 'm5', 'uniform', 26, 'two_year', False),
    ('ridge_weighted91', 'm5', 'weighted91', 26, 'two_year', False),
    ('ridge_weighted182', 'm5', 'weighted182', 26, 'two_year', False),
]


def save(path, value):
    with Path(path).open('x', encoding='utf-8') as f:
        json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def pins():
    paths = [Path(__file__), *Path('src/agent2').glob('*.py'),
             Path('src/contributors/jimmy/jimmy_sp500_stagewise_absolute_huber_r12.py'),
             Path('src/contributors/jimmy/jimmy_sp500_recent_weighted_ridge.py')]
    return {p.as_posix(): digest(p) for p in paths}


def prepare(root):
    assert digest(ARCHIVE) == '2cbb8f3cd9c2ac904a9166d066d41c0b127a6babe45d85e67b1e140c46c99ed5'
    assert digest(DAILY) == 'e8322aea157372772543ed82d4bfd52b8a67ba334b992fe4dd96effe7a96e667'
    root.mkdir(parents=True, exist_ok=False)
    entries, missing = [], []
    with zipfile.ZipFile(ARCHIVE) as outer:
        for name in sorted(outer.namelist()):
            match = re.search(r'/(\d{8})_1min\.zip$', name)
            if not match or '__MACOSX' in name:
                continue
            day = pd.Timestamp(match[1]).strftime('%Y-%m-%d')
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                names = [n for n in inner.namelist() if n.endswith('SPX.csv') and '__MACOSX' not in n]
            if len(names) == 1:
                entries.append((day, name, names[0]))
            else:
                missing.append(dict(date=day, reason='SPX file absent or ambiguous', count=len(names)))
        dates = [d for d, _, _ in entries]
        assert dates == sorted(set(dates)) and len(dates) == 711
        cuts = [0, len(dates)*3//5, len(dates)*4//5, len(dates)]
        parts = {n: dict(start=dates[a], end=dates[b-1], rows=b-a,
                        dates_sha256=hashlib.sha256('\n'.join(dates[a:b]).encode()).hexdigest())
                 for n, a, b in zip(('training', 'validation', 'test'), cuts, cuts[1:])}
        protocol = dict(author='jimmy', run='r19', baseline_commit='278255703355b8aeaf68ef548c14540c6cf06094',
            candidates=CANDIDATES, factors=FEATURES, sources=SOURCES, partitions=parts,
            split='floor(.6N),floor(.8N),N of SPX-file session sequence; metadata only before freeze',
            extraction='Asia/Shanghai hypothesis; primary last row within inclusive XNYS open/close; sensitivity last strictly before close; no postclose rows',
            gaps='Retain partial intraday days if terminal row is within 1 minute of close. No volume, no imputation. Missing SPX dates remain gaps; Agent2 calendar ordinals reject factor windows crossing gaps.',
            horizon='Friday12UTC to next-Friday XNYS close, 7 calendar days, DST/early-close aware; holiday targets excluded, never shifted',
            training='Weekly matured-label refits; min52 except two-year variants min26. r03 frozen variants freeze at first eligible origin. All heldout stages reuse training-end states; NO validation fit, NO80% refit.',
            common_samples='Intersect valid origins across sources and factor definitions BEFORE fitting; native min26 outputs additionally retained. Main training table uses origins eligible for every min52 candidate. Heldout all candidates same origins.',
            source_control='Yahoo restricted to same start and existing SPX dates; same cutpoints, no old history pooled. Native targets source-specific; additionally score all against common Yahoo current-history target.',
            timing='Assume daily proxy available one hour after XNYS close; publication/revision/timezone unverified',
            metrics='MAPE, worst/p95/worst-decile APE, RMSE, mean max(0,50-5APE), chronological thirds and years; no winner; lowerMAPE/no-worse-worst gate descriptive',
            failures='Record solver/eligibility failures; no lowering minimum or hyperparameter repairs after outcomes. Do not rank incomplete comparisons.',
            exposure='Dates/source values and previous historical partitions already inspected. All new stages exploratory, never unseen.',
            unsupported='Catalogue topics are not implemented variants; historical2015 evaluation start cannot be recreated with2024-only source. Rolling156 cap may be nonbinding; frozen fitting dates necessarily new.',
            input_hashes={ARCHIVE.as_posix(): digest(ARCHIVE), DAILY.as_posix(): digest(DAILY)},
            code_hashes=pins(), environment=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,exchange_calendars=xcals.__version__),
            sources_of_variants=['r01 original OLS/Ridge expanding/rolling','r03 factors/frozen-refit','r04 shrink50','r09 uniform/recency','r12 LAD/Huber','r15-r17 stronger alpha/window'],
            publication=False, group_adoption=False)
        save(root/'protocol.json', protocol)
        (root/'protocol.sha256').write_text(digest(root/'protocol.json'))
        # Numerical extraction occurs only after immutable-by-convention rule freeze.
        cal = xcals.get_calendar('XNYS', start=dates[0], end=dates[-1])
        records, quality = [], []
        for day, name, inner_name in entries:
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                raw = inner.read(inner_name)
            f = pd.read_csv(io.BytesIO(raw), encoding='utf-8-sig')
            stamp = pd.to_datetime(f['时间']).dt.tz_localize('Asia/Shanghai').dt.tz_convert('UTC')
            op, cl = cal.session_open(day), cal.session_close(day)
            assert stamp.is_monotonic_increasing and not stamp.duplicated().any()
            assert f['代码'].eq('SPX').all()
            vals = {}
            for source, mask in [('minute_session_last',(stamp>=op)&(stamp<=cl)),
                                 ('minute_preclose',(stamp>=op)&(stamp<cl))]:
                subset = f.loc[mask]
                end = stamp.loc[mask].iloc[-1]
                assert cl-end <= pd.Timedelta(minutes=1), (day, source, end)
                vals[source] = float(subset['收盘价'].iloc[-1])
                # Independent standard-library extraction checks pandas row selection.
                parsed = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
                checked = [r for r in parsed if op <= pd.Timestamp(r['时间']).tz_localize('Asia/Shanghai').tz_convert('UTC') <= cl
                           and (source!='minute_preclose' or pd.Timestamp(r['时间']).tz_localize('Asia/Shanghai').tz_convert('UTC')<cl)]
                assert abs(float(checked[-1]['收盘价'])-vals[source]) < 1e-8
            records.append(dict(date=day, **vals))
            expected = pd.date_range(op, cl, freq='min', inclusive='left')
            quality.append(dict(date=day, missing_start_label_minutes=len(expected.difference(pd.DatetimeIndex(stamp)))))
    table = pd.DataFrame(records)
    old = pd.read_csv(DAILY).set_index('date').value
    table['yahoo_matched'] = table.date.map(old)
    for source in SOURCES:
        for part, a, b in zip(parts, cuts, cuts[1:]):
            folder = root/'inputs'/source/part
            folder.mkdir(parents=True)
            f = table.iloc[a:b][['date',source]].rename(columns={source:'value'}).dropna()
            f.to_csv(folder/'data.csv', index=False)
    save(root/'source_quality.json', dict(missing_files=missing, intraday_gaps=[q for q in quality if q['missing_start_label_minutes']],
         numerical_parser_checks=len(records)*2, sources_unverified=True))
    save(root/'inputs.json', {p.relative_to(root).as_posix():digest(p) for p in (root/'inputs').rglob('*.csv')})
    print(json.dumps(parts, indent=2))


def checked(root):
    p = read(root/'protocol.json')
    assert digest(root/'protocol.json') == (root/'protocol.sha256').read_text()
    assert all(digest(k)==v for k,v in p['code_hashes'].items())
    return p


def frame_for(root, source, stage, protocol):
    names = ('training','validation','test')
    frames=[]
    hashes=read(root/'inputs.json')
    for name in names[:names.index(stage)+1]:
        path = root/'inputs'/source/name/'data.csv'
        assert digest(path)==hashes[path.relative_to(root).as_posix()]
        frames.append(pd.read_csv(path))
    f=pd.concat(frames,ignore_index=True)
    assert f.date.is_unique and f.date.is_monotonic_increasing
    assert np.isfinite(f.value).all() and (f.value>0).all()
    f['event_time']=[close_time(d,dict(calendar='XNYS')) for d in f.date]
    f['available_time']=f.event_time+pd.Timedelta(hours=1)
    cal=xcals.get_calendar('XNYS',start=protocol['partitions']['training']['start'],end=protocol['partitions']['test']['end'])
    f['calendar_ordinal']=f.date.map({str(s.date()):i for i,s in enumerate(cal.sessions)})
    return f


def examples_for(frame, factor):
    cfg=dict(price_dataset='price',market=dict(calendar='XNYS'),horizon_days=7,
        factors=[dict(dataset='price',kind=k,lookback=n) for k,n in FEATURES[factor]],
        origins=[str(t) for t in pd.date_range(frame.date.min()+'T12:00Z',frame.date.max()+'T12:00Z',freq='W-FRI')])
    return build_examples({'price':frame},cfg)


def train_rows(examples, cutoff, window):
    t=eligible_training(examples,cutoff,dict(kind='rolling',window_origins=156) if window=='rolling' else dict(kind='expanding'))
    if window=='two_year':
        t=[e for e in t if e['origin']>=cutoff-pd.DateOffset(years=2)]
    return t


def fit_state(spec, train, cutoff):
    name, factor, family, minimum, window, frozen=spec
    if len(train)<minimum:
        raise ValueError(f'Insufficient matured labels: {len(train)} < {minimum}')
    assert all(t['origin']<cutoff and t['label_available_at']<=cutoff for t in train)
    x,y=[t['x'] for t in train],[t['y'] for t in train]
    if family in ('mape_lad','huber1','huber0'):
        state=robust_fit(family,x,y)
    elif family in ('uniform','weighted91','weighted182'):
        ages=[(cutoff-t['label_available_at']).total_seconds()/86400 for t in train]
        state=fit_weighted(x,y,ages,{'uniform':None,'weighted91':91,'weighted182':182}[family])
    else:
        state=ReturnModel('ridge' if family=='ridge10' else family,10 if family=='ridge10' else 1).fit(x,y).state()
    return dict(state=state,n_train=len(train),cutoff=str(cutoff),
                train_origins=[str(t['origin']) for t in train],
                latest_label=str(max(t['label_available_at'] for t in train)))


def forecast(state, x, base, shrink=1):
    r=float(state['intercept']+((np.asarray(x)-state['mean'])/state['scale'])@state['coefficients'])
    value=base*(1+shrink*r)
    # Independent high precision calculation from the saved state.
    with localcontext() as ctx:
        ctx.prec=50
        d=lambda v:Decimal(str(v))
        rr=d(state['intercept'])+sum((d(v)-d(m))/d(s)*d(c) for v,m,s,c in zip(x,state['mean'],state['scale'],state['coefficients']))
        independent=float(d(base)*(1+d(shrink)*rr))
    assert abs(value-independent)<1e-8
    if not np.isfinite(value) or value<=0:
        raise ValueError('Invalid forecast')
    return value


def metrics(df):
    if df.empty:
        return {}
    result={}
    for (source,model),g in df.groupby(['source','model']):
        a=accuracy(g.actual,g.predicted)
        ape=100*np.abs(g.predicted.to_numpy()-g.actual.to_numpy())/g.actual.to_numpy()
        a.update(p95_ape=float(np.quantile(ape,.95)),worst_decile=float(np.sort(ape)[-max(1,int(np.ceil(len(ape)/10))):].mean()),
                 mean_capped_marks=float(np.maximum(0,50-5*ape).mean()),
                 first_origin=g.origin.min(),last_origin=g.origin.max(),
                 by_year={str(y):accuracy(h.actual,h.predicted) for y,h in g.groupby(g.origin.str[:4])},
                 thirds=[accuracy(h.actual,h.predicted) for h in np.array_split(g.sort_values('origin'),3) if len(h)])
        result[source+'/'+model]=a
    return result


def stage(root, name):
    protocol=checked(root)
    if name!='training':
        previous='training' if name=='validation' else 'validation'
        marker=read(root/previous/'complete.json')
        assert digest(root/previous/'results.json')==marker['results_sha256']
        assert digest(root/'training'/'end_states.json')==read(root/'training'/'complete.json')['states_sha256']
    out=root/name
    out.mkdir(exist_ok=False)
    save(out/'access.json',dict(stage=name,at=str(pd.Timestamp.now(tz='UTC')),old_protected_files_opened=False,
                              fit_allowed=name=='training',previously_exposed=True))
    all_examples, exclusions = {}, {}
    for source in SOURCES:
        f=frame_for(root,source,name,protocol)
        for factor in FEATURES:
            es,ex=examples_for(f,factor)
            all_examples[source,factor]=es
            exclusions[source+'/'+factor]=ex
    # Metadata/feature eligibility intersection; neither errors nor target levels select samples.
    common=set.intersection(*[{e['origin'] for e in es} for es in all_examples.values()])
    part=protocol['partitions'][name]
    cutoff=close_time(protocol['partitions']['training']['end'],dict(calendar='XNYS'))+pd.Timedelta(hours=1)
    if name!='training':
        frozen=read(root/'training'/'end_states.json')
    else:
        frozen={}
    rows,audits,failures,eligibility=[],[],[],[]
    ref={e['origin']:e['actual'] for e in all_examples['yahoo_matched','m5']}
    for source in SOURCES:
        for spec in CANDIDATES:
            model,factor,family,minimum,window,fixed=spec
            key=source+'/'+model
            es=all_examples[source,factor]
            first_state=None
            for e in es:
                if e['origin'] not in common or not part['start']<=str(e['target_time'].date())<=part['end']:
                    continue
                if name!='training' and e['origin']<=cutoff:
                    continue
                if name=='training':
                    t=train_rows(es,e['origin'],window)
                    if len(t)<minimum:
                        eligibility.append(dict(source=source,model=model,origin=str(e['origin']),n=len(t),required=minimum))
                        continue
                    try:
                        if not fixed or first_state is None:
                            fitted=fit_state(spec,t,e['origin'])
                            if fixed: first_state=fitted
                            audits.append(dict(source=source,model=model,**fitted))
                        else: fitted=first_state
                    except (ValueError,np.linalg.LinAlgError) as exc:
                        failures.append(dict(source=source,model=model,origin=str(e['origin']),error=str(exc)))
                        continue
                else:
                    if key not in frozen:
                        failures.append(dict(source=source,model=model,error='No feasible training-end state'))
                        break
                    fitted=frozen[key]
                assert pd.Timestamp(fitted['latest_label'])<= (e['origin'] if name=='training' else cutoff)
                assert all(pd.Timestamp(t)<=e['origin'] for t in e['feature_available_at'])
                try:
                    shrink=.5 if model.endswith('shrink50') else 1
                    value=forecast(fitted['state'],e['x'],e['base'],shrink)
                    rows.append(dict(source=source,model=model,origin=str(e['origin']),target_time=str(e['target_time']),
                         actual=e['actual'],reference_actual=ref[e['origin']],base=e['base'],predicted=value,
                         x=json.dumps(e['x']),n_train=fitted['n_train'],state_sha256=hashlib.sha256(json.dumps(fitted,sort_keys=True).encode()).hexdigest()))
                except ValueError as exc:
                    failures.append(dict(source=source,model=model,origin=str(e['origin']),error=str(exc)))
            if name=='training':
                try:
                    frozen[key]=first_state if fixed and first_state else fit_state(spec,train_rows(es,cutoff,window),cutoff)
                except (ValueError,np.linalg.LinAlgError) as exc:
                    failures.append(dict(source=source,model=model,error='Training-end fit: '+str(exc)))
    df=pd.DataFrame(rows)
    assert not df.empty and not df.duplicated(['source','model','origin']).any()
    groups=list(df.groupby(['source','model']))
    matched=set.intersection(*[set(g.origin) for _,g in groups])
    assert len(groups)==len(SOURCES)*len(CANDIDATES), 'Incomplete candidate coverage; inspect failures'
    main=df[df.origin.isin(matched)].copy()
    assert len(main)==len(matched)*len(SOURCES)*len(CANDIDATES)
    shared=main.copy();shared['actual']=shared.reference_actual
    df.to_csv(out/'predictions_native_eligibility.csv',index=False)
    main.to_csv(out/'predictions_matched.csv',index=False)
    save(out/'fit_history.json',audits)
    save(out/'exclusions.json',dict(source_feature_exclusions=exclusions,insufficient_labels=eligibility,failures=failures))
    result=dict(stage=name,matched_origins=len(matched),metrics_native_targets=metrics(main),
                metrics_common_yahoo_target=metrics(shared),native_eligibility_metrics=metrics(df),
                failures=failures,fit_performed=name=='training',frozen_training_cutoff=str(cutoff),
                independent_holdout=False,settings_tuned_on_later_outcomes=False,
                arithmetic_checks=len(df),no_change_checks=bool(np.all(df.loc[df.model=='no_change','predicted']==df.loc[df.model=='no_change','base'])))
    save(out/'results.json',result)
    if name=='training':save(out/'end_states.json',frozen)
    save(out/'integrity.json',{p.name:digest(p) for p in out.iterdir() if p.is_file()})
    save(out/'complete.json',dict(results_sha256=digest(out/'results.json'),states_sha256=digest(root/'training'/'end_states.json')))
    print(json.dumps(dict(stage=name,origins=len(matched),failures=failures,
        mape={k:round(v['mape'],6) for k,v in result['metrics_native_targets'].items() if k.startswith('minute_session_last/')}),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','training','validation','test'])
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    prepare(args.root) if args.action=='prepare' else stage(args.root,args.action)
