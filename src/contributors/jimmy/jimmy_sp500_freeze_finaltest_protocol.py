"""Freeze an individual research candidate from authorised development data only."""
import argparse
import json
from pathlib import Path

import pandas as pd
import exchange_calendars as xcals

from src.agent2.backtesting import build_examples
from src.agent2.data import close_time, digest
from src.agent2.models import ReturnModel
from src.contributors.jimmy.jimmy_sp500_combined80_walkforward import SPLIT, load_development_partition
from src.contributors.jimmy.jimmy_sp500_factor_policy_training import CONFIG


def freeze_states(examples, cutoff):
    eligible = [e for e in examples if e['origin'] < cutoff and e['label_available_at'] <= cutoff]
    if len(eligible) < 52:
        raise ValueError('At least 52 matured development labels required')
    states = {name: ReturnModel(name,1).fit([e['x'] for e in eligible],[e['y'] for e in eligible]).state()
              for name in ('no_change','ridge')}
    return states, len(eligible), str(max(e['label_available_at'] for e in eligible))


def prepare(output):
    out = Path(output)
    out.mkdir(parents=True,exist_ok=False)
    split = json.loads((SPLIT/'split_manifest.json').read_text())
    cfg = json.loads(CONFIG.read_text())
    frames = [load_development_partition(SPLIT,n,split['partitions'][n])[0] for n in ('training','validation')]
    combined = pd.concat(frames,ignore_index=True)
    combined['event_time'] = [close_time(d,dict(calendar='XNYS')) for d in combined.date]
    combined['available_time'] = combined.event_time + pd.Timedelta(hours=1)
    sessions = xcals.get_calendar('XNYS',start=combined.date.min(),end=combined.date.max()).sessions
    ordinal = {str(d.date()):i for i,d in enumerate(sessions)}
    combined['calendar_ordinal'] = combined.date.map(ordinal)
    cfg['origins'] = [str(t) for t in pd.date_range('2010-01-15T12:00:00Z',combined.date.max()+'T12:00:00Z',freq='W-FRI')]
    examples, excluded = build_examples({'price':combined},cfg)
    cutoff = pd.Timestamp('2023-06-09T23:59:59Z')
    states,n,latest = freeze_states(examples,cutoff)
    protocol = dict(author='Jimmy',status='frozen_individual_research_candidate_not_group_approved',
       created_at=str(pd.Timestamp.now(tz='UTC')),script_sha256=digest(Path(__file__)),
       coursework_docx_sha256='b7eca4883be850fdd4c5604b5f5ea4d8828d87cc16d3cdc7d2468ea8c996e5be',
       rationale='Brief requires one/two factors, not ML. Ridge is a transparent factor candidate; no dependable superiority established.',
       primary='ridge',benchmark='no_change',factor='Five-session simple momentum P[t]/P[t-5]-1',
       mechanism='Short-horizon persistence hypothesis; reversal/noise/regime instability are alternatives',
       alpha=1,states=states,fit_cutoff=str(cutoff),matured_examples=n,latest_label_available=latest,
       fit_policy='Fit on all matured first-80% labels; coefficients/scaling fixed throughout final test; no updates',
       input_partitions={name:split['partitions'][name] for name in ('training','validation')},
       development_exclusions=excluded,test_partition_metadata=split['partitions']['test'],
       test_csv_opened=False,test_execution_authorised=False,group_approval=False,publication_authorised=False,
       evaluation=dict(origin_start='2023-06-16T12:00:00Z',origin_end='2026-10-16T12:00:00Z',
           frequency='Friday noon UTC',target='Official S&P 500 price-index close on following Friday',horizon_calendar_days=7,
           exclusions='Exclude non-session/missing targets; do not shift dates; all models use identical origins',
           features='Earlier test closes may inform later as-of factors/base; test labels never refit the model',
           missing_values='No silent fill; quality/source mismatch stops evaluation'),
       timing='One hour after XNYS close assumed; publication/revisions unverified; exploratory only',
       metrics=['MAPE primary','RMSE index points','maximum APE','95th percentile APE','annual descriptive errors'],
       uncertainty=dict(method='Circular-block bootstrap of paired APE differences',repetitions=2000,seed=20261101,primary_block=8,sensitivity_blocks=[4,13]),
       acceptance=['Ridge MAPE lower than unchanged','Upper primary 95% paired-difference interval below zero','Maximum APE no worse'],
       stopping='Evaluate once after explicit access approval; preserve all failures; no tuning/reopening as fresh test',
       failure_action='Report failure; no automatic alternate-model selection or repeated test; seek human methodological decision',
       deployment='Historical test candidate only; not the November 2026 submission state or Agent 3 approval',
       adverse_scenario='Sharp selloff/reversal: momentum may lag and a fitted positive drift may worsen downside error')
    path=out/'protocol.json'
    path.write_text(json.dumps(protocol,indent=2))
    (out/'protocol.sha256').write_text(digest(path))
    print(json.dumps(dict(protocol_sha256=digest(path),matured_examples=n,latest_label_available=latest,test_opened=False)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True)
    prepare(p.parse_args().output)
