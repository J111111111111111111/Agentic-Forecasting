"""Delayed issuance using unchanged live fitting code and an explicit completed session.

Retains actual wall-clock acquisition, fitting and issuance times. Does not backdate.
"""
import inspect
import json
from pathlib import Path
import pandas as pd
from src.agent2.data import digest
from src.contributors.jimmy import jimmy_sp500_prospective_forecasts as scheduled


def run(session):
    now = pd.Timestamp.now(tz='UTC')
    cal = scheduled.calendar('2010-01-01', now + pd.Timedelta(days=370))
    if not cal.is_session(session):
        raise ValueError('Exchange session required')
    if not cal.session_close(session) + pd.Timedelta(hours=1) <= now < cal.session_open(cal.next_session(session)):
        raise ValueError('Delayed issuance requires close plus one hour and must precede next session open')
    setup = scheduled.ROOT / 'setup'
    for name, expected in json.loads((setup/'complete.json').read_text())['stage_hashes'].items():
        if digest(setup/name) != expected:
            raise ValueError('Frozen setup changed')
    if digest(scheduled.__file__) != json.loads((setup/'protocol.json').read_text())['script_sha256']:
        raise ValueError('Original live code changed')
    for path in (scheduled.ROOT/'runs').glob('*/forecast.json'):
        saved = json.loads(path.read_text())
        if any(row['baseline_date'] == session for row in saved['forecasts']):
            raise ValueError('Session already issued; reuse original evidence')
    original = inspect.getsource(scheduled.live)
    needle = "day=now.tz_convert('Europe/London').date()"
    if original.count(needle) != 1:
        raise ValueError('Unexpected live code structure')
    # Change only baseline session selection, never the actual clock or fit cutoff.
    adapted = original.replace(needle, 'day=pd.Timestamp(delayed_session).date()')
    namespace = dict(vars(scheduled), delayed_session=session)
    exec(compile(adapted, __file__ + ':adapted_live', 'exec'), namespace)
    namespace['live']('latest')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--session', required=True)
    run(parser.parse_args().session)
