"""Explicitly requested five-minute preliminary checks; frozen inputs, real times."""
from datetime import datetime, timezone
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[3]
REPO=ROOT/'.tmp/r19-final-verification-f72d4b4'
sys.path.insert(0,str(REPO))
from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_disclosed as c
from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_handoff as h


def main():
    now=c.utc(c.now())
    start=c.utc('2026-11-13T11:30:00Z')
    end=c.utc(c.CUTOFF)
    c.require(start<=now<end,'Outside authorised preliminary window; noon run is separate')
    slot=now.floor('5min')
    output=ROOT/'data/research/jimmy/r19-countdown-20261113'/slot.strftime('%Y%m%dT%H%M%SZ')
    if (output/'prediction.json').exists():
        print((output/'prediction.json').read_text());return
    h.verify_release()
    v=REPO/'data/r19-jimmy-independent-20261113/variant'
    config=c.read(v/'execution-config.json')
    c.require(c.canonical(config)=='31e4c6032c146d0a228822aa0706a52c2bfcad10704fb9ba0bd6eb66f327a19e','Configuration changed')
    rows,checks=c.input_checks(v/'inference',now,'submission')
    for key in ('csv_sha256','manifest_sha256','source_sha256'):
        c.require(checks[key]==config[key],'Input identity changed')
    model=c.read(h.HANDOFF/'model/model.json')
    result=c.arithmetic(model['record']['state'],rows,checks)
    record=dict(status='PRELIMINARY_RESEARCH_NOT_SUBMISSION',author='Jimmy',
        scheduled_slot_utc=slot.isoformat(),issued_at_utc=c.now(),information_asof_utc=now.isoformat(),
        target='2026-11-20T21:00:00Z',model_key=c.KEY,model_sha256=h.MODEL_SHA,state_sha256=h.STATE_SHA,
        configuration_sha256=c.canonical(config),source_commit=config['source_commit'],
        source_sha256=checks['source_sha256'],csv_sha256=checks['csv_sha256'],
        baseline_date=checks['last_date'],baseline=checks['base_close'],factor_order=c.FACTOR_ORDER,
        factors=checks['factors'],calculation=result,strict_agent3_certified=False,
        human_submission_approved=False,refit=False,
        limitations=['Repeated frozen-state calculation, not new information or independent samples',
        'Earlier than trained Friday-noon origin convention','Yahoo historical publication/revisions unverified'])
    output.mkdir(parents=True,exist_ok=False)
    c.write(output/'prediction.json',record)
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
