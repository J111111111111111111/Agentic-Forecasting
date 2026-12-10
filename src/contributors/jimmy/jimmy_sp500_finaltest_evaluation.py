"""One explicitly authorised evaluation of r06; no fitting or test-time tuning."""
import argparse
import json
from pathlib import Path

import pandas as pd
import numpy as np
import exchange_calendars as xcals

from src.agent1.validation import validate
from src.agent2.data import digest, close_time
from src.agent2.backtesting import build_examples
from src.agent2.metrics import summarise
from src.contributors.jimmy.jimmy_sp500_combined80_walkforward import SPLIT, load_development_partition
from src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation import restore, bootstrap

PROTOCOL_ROOT=Path('data/research/jimmy/2026-11-02-sp500-finaltest-protocol-r06')


def load_test(entry, authorised):
    if authorised is not True:
        raise ValueError('Explicit final-test authorisation required before access')
    if Path(entry['csv']) != Path('protected/test/data.csv'):
        raise ValueError('Exact test path required')
    csv=SPLIT/entry['csv']
    manifest=csv.parent/'manifest.json'
    if digest(csv)!=entry['csv_sha256'] or digest(manifest)!=entry['manifest_sha256']:
        raise ValueError('Final-test integrity mismatch')
    f=pd.read_csv(csv)
    if len(f)!=entry['rows'] or f.date.min()!=entry['start'] or f.date.max()!=entry['end']:
        raise ValueError('Final-test bounds mismatch')
    meta=json.loads(manifest.read_text())
    q=validate(f,meta['spec'],entry['start'],entry['end'])
    if q['requires_review']:
        raise ValueError('Final-test numeric/calendar quality requires review')
    if not (f.source.eq('yahoo').all() and f.unit.eq('index_points').all()
            and f.dataset_id.eq('sp500_price').all() and f.available_at.isna().all()):
        raise ValueError('Unexpected final-test identity or publication metadata')
    return f,q


def evaluate(output, authorised=False):
    if authorised is not True:
        raise ValueError('Explicit final-test authorisation required')
    pth=PROTOCOL_ROOT/'protocol.json'
    expected='a1394ad9ba15e853784cbaf2afedfea06df50eeadce6299b77a57099fd7e6306'
    assert digest(pth)==expected==(PROTOCOL_ROOT/'protocol.sha256').read_text()
    p=json.loads(pth.read_text())
    out=Path(output)
    out.mkdir(parents=True,exist_ok=False)
    # Reserve once at the original protocol, not merely at an arbitrary output.
    with (PROTOCOL_ROOT/'finaltest_access.json').open('x') as stream:
        json.dump(dict(author='Jimmy',authorised=True,opened_at=str(pd.Timestamp.now(tz='UTC')),
                       scope='User explicitly requested execution after frozen-protocol review',
                       protocol_sha256=expected,output=str(out),evaluator_sha256=digest(Path(__file__))),stream,indent=2)
    (out/'protocol.json').write_bytes(pth.read_bytes())
    frames=[load_development_partition(SPLIT,n,p['input_partitions'][n])[0] for n in ('training','validation')]
    test,quality=load_test(p['test_partition_metadata'],authorised)
    frames.append(test)
    combined=pd.concat(frames,ignore_index=True)
    assert combined.date.is_monotonic_increasing and not combined.date.duplicated().any()
    combined['event_time']=[close_time(d,dict(calendar='XNYS')) for d in combined.date]
    combined['available_time']=combined.event_time+pd.Timedelta(hours=1)
    sessions=xcals.get_calendar('XNYS',start=combined.date.min(),end=combined.date.max()).sessions
    ordinal={str(d.date()):i for i,d in enumerate(sessions)}
    combined['calendar_ordinal']=combined.date.map(ordinal)
    cfg=dict(price_dataset='price',market=dict(calendar='XNYS'),horizon_days=7,
             max_price_staleness_days=7,factors=[dict(dataset='price',kind='momentum',lookback=5)],
             origins=[str(t) for t in pd.date_range(p['evaluation']['origin_start'],p['evaluation']['origin_end'],freq='W-FRI')])
    examples,excluded=build_examples({'price':combined},cfg)
    models={name:restore(state) for name,state in p['states'].items()}
    rows=[]
    for e in examples:
        assert p['test_partition_metadata']['start']<=str(e['target_time'].date())<=p['test_partition_metadata']['end']
        assert all(pd.Timestamp(t)<=e['origin'] for t in e['feature_available_at'])
        assert e['base_available_at']<=e['origin']
        for name,model in models.items():
            forecast=e['base']*(1+float(model.predict([e['x']])[0]))
            assert np.isfinite(forecast) and forecast>0
            # Independent arithmetic from the frozen scalar state.
            s=p['states'][name]
            direct=e['base']*(1+s['intercept']+sum((x-m)/scale*b for x,m,scale,b in zip(e['x'],s['mean'],s['scale'],s['coefficients'])))
            assert np.isclose(forecast,direct,rtol=1e-12)
            rows.append(dict(origin=str(e['origin']),target_time=str(e['target_time']),model=name,
                             actual=e['actual'],predicted=forecast,base=e['base'],feature=e['x'][0]))
    predictions=pd.DataFrame(rows)
    metrics=summarise(predictions)
    ridge=predictions[predictions.model=='ridge'].set_index('origin')
    base=predictions[predictions.model=='no_change'].set_index('origin')
    assert ridge.index.equals(base.index)
    delta=(100*abs(ridge.predicted-ridge.actual)/ridge.actual-100*abs(base.predicted-base.actual)/base.actual).to_numpy()
    intervals={str(b):bootstrap(delta,b) for b in (4,8,13)}
    gates=dict(lower_mape=metrics['ridge']['mape']<metrics['no_change']['mape'],
               interval_below_zero=intervals['8'][1]<0,
               maximum_error_not_worse=metrics['ridge']['worst_ape']<=metrics['no_change']['worst_ape'])
    result=dict(author='Jimmy',status='final_test_completed_exploratory_timing',origins=len(ridge),
                first_origin=ridge.index.min(),last_origin=ridge.index.max(),metrics=metrics,
                quality=quality,exclusions=excluded,intervals=intervals,gates=gates,passes_all=all(gates.values()),
                fitted_on_test=False,model_states_unchanged=all(models[n].state()==s for n,s in p['states'].items()),
                group_approval=False,production_readiness=False,protocol_sha256=expected)
    predictions.to_csv(out/'predictions.csv',index=False)
    (out/'results.json').write_text(json.dumps(result,indent=2))
    (out/'integrity.json').write_text(json.dumps({f.name:digest(f) for f in out.iterdir() if f.is_file()},indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ('quality','exclusions','metrics')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    parser.add_argument('--authorised-final-test',action='store_true')
    a=parser.parse_args()
    evaluate(a.output,a.authorised_final_test)
