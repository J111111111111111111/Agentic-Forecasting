"""Explicitly authorised 80% development retest; final test paths are refused."""
import argparse
import copy
import json
from pathlib import Path

import exchange_calendars as xcals
import pandas as pd

from src.agent1.validation import validate
from src.agent2.data import digest, close_time
from src.agent2.backtesting import backtest
from src.contributors.jimmy.jimmy_sp500_factor_policy_training import CONFIG
from src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation import bootstrap

SPLIT = Path('data/agent2/partitions/jimmy/2026-10-27-sp500-60-20-20-r01')


def load_development_partition(root, name, entry):
    if name not in ('training', 'validation'):
        raise ValueError('Only training and validation authorised; final test refused')
    csv = root / entry['csv']
    expected = Path('training/data.csv') if name == 'training' else Path('protected/validation/data.csv')
    if Path(entry['csv']) != expected:
        raise ValueError('Unexpected partition path')
    manifest = csv.parent / 'manifest.json'
    if digest(csv) != entry['csv_sha256'] or digest(manifest) != entry['manifest_sha256']:
        raise ValueError('Partition integrity mismatch')
    meta = json.loads(manifest.read_text())
    frame = pd.read_csv(csv)
    if len(frame) != entry['rows'] or frame.date.min() != entry['start'] or frame.date.max() != entry['end']:
        raise ValueError('Partition bounds mismatch')
    quality = validate(frame, meta['spec'], entry['start'], entry['end'])
    if quality['requires_review']:
        raise ValueError('Numeric/calendar quality requires review')
    if not (frame.source.eq('yahoo').all() and frame.unit.eq('index_points').all()
            and frame.dataset_id.eq('sp500_price').all() and frame.available_at.isna().all()):
        raise ValueError('Unexpected identity or publication metadata')
    return frame, quality


def run(output):
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    cfg = json.loads(CONFIG.read_text())
    split = json.loads((SPLIT/'split_manifest.json').read_text())
    protocol = dict(author='Jimmy', scope='User explicitly authorised training plus validation (first 80%) retest',
                    test_access=False, prior_validation_exposed=True, independent_validation=False,
                    method='Five-session fractional momentum, Ridge alpha=1 and unchanged-price benchmark',
                    policy='Expanding weekly walk-forward; only earlier matured labels; no tuning',
                    timing='One hour after XNYS close assumed; revisions unverified',
                    evaluation_start='2015-01-02T12:00:00Z', horizon_days=7,
                    input_partitions={n: split['partitions'][n] for n in ('training','validation')},
                    source_config=cfg, script_sha256=digest(Path(__file__)))
    (out/'protocol.json').write_text(json.dumps(protocol,indent=2))
    frames, quality = [], {}
    for name in ('training','validation'):
        frame, quality[name] = load_development_partition(SPLIT,name,protocol['input_partitions'][name])
        frames.append(frame)
    combined = pd.concat(frames,ignore_index=True)
    assert combined.date.is_monotonic_increasing and not combined.date.duplicated().any()
    combined['event_time'] = [close_time(d,dict(calendar='XNYS')) for d in combined.date]
    combined['available_time'] = combined.event_time + pd.Timedelta(hours=1)
    sessions = xcals.get_calendar('XNYS',start=combined.date.min(),end=combined.date.max()).sessions
    ordinal = {str(d.date()):i for i,d in enumerate(sessions)}
    combined['calendar_ordinal'] = combined.date.map(ordinal)
    cfg = copy.deepcopy(cfg)
    cfg['origins'] = [str(t) for t in pd.date_range('2010-01-15T12:00:00Z',combined.date.max()+'T12:00:00Z',freq='W-FRI')]
    cfg['evaluation'] = dict(start=protocol['evaluation_start'],end=combined.date.max()+'T23:59:59Z')
    cfg['models'] = [dict(name='no_change'),dict(name='ridge',alpha=1)]
    result = backtest({'price':combined},cfg)
    predictions = result.pop('predictions')
    assert not predictions.empty
    assert pd.to_datetime(predictions.target_time,utc=True).max() <= combined.event_time.max()
    for audit in result['fit_audit']:
        assert pd.Timestamp(audit['latest_label_available']) <= pd.Timestamp(audit['origin'])
    predictions.to_csv(out/'predictions.csv',index=False)
    base = predictions[predictions.model=='no_change'].set_index('origin')
    ridge = predictions[predictions.model=='ridge'].set_index('origin')
    assert base.index.equals(ridge.index)
    delta = (100*abs(ridge.predicted-ridge.actual)/ridge.actual-100*abs(base.predicted-base.actual)/base.actual).to_numpy()
    result.update(author='Jimmy', status='exploratory_combined80_development', rows=len(combined),
                  start=combined.date.min(),end=combined.date.max(),origins=len(base),
                  first_origin=base.index.min(), last_origin=base.index.max(),
                  quality=quality,test_opened=False,independent_validation=False,
                  paired_ape_difference_interval95_block8=bootstrap(delta,8))
    (out/'config.json').write_text(json.dumps(cfg,indent=2))
    (out/'results.json').write_text(json.dumps(result,indent=2))
    (out/'integrity.json').write_text(json.dumps({p.name:digest(p) for p in out.iterdir() if p.is_file()},indent=2))
    return {k:result[k] for k in ('rows','start','end','origins','first_origin','last_origin','metrics','paired_ape_difference_interval95_block8','failed_origins')}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    print(json.dumps(run(parser.parse_args().output),indent=2))
