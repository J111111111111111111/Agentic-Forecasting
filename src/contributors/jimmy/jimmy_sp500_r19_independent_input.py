"""Prepare a separate pre-cutoff input variant using the published calculator.

Never modifies the published handoff, model, raw snapshot or strict Agent 3.
"""
import argparse
import json
from pathlib import Path
import shutil
import sys


def prepare(repository, acquisition, snapshot, output):
    repository, acquisition = Path(repository).resolve(), Path(acquisition).resolve()
    snapshot, output = Path(snapshot).resolve(), Path(output).resolve()
    sys.path.insert(0, str(repository))
    from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_disclosed as c
    from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_handoff as h
    h.verify_release()
    c.require(c.utc(c.now()) < c.utc(c.CUTOFF), 'Preparation must finish before cutoff')
    meta = c.read(snapshot/'manifest.json')
    raw = Path(meta['raw_path'])
    raw = raw if raw.is_absolute() else acquisition/raw
    c.require(raw.resolve().is_relative_to(acquisition), 'Raw file outside declared acquisition root')
    c.require(c.sha(raw) == meta['raw_sha256'], 'Raw source checksum mismatch')
    c.require(c.sha(snapshot/'data.csv') == meta['csv_sha256'], 'CSV checksum mismatch')
    quality = c.read(snapshot/'quality.json')
    c.require(not any(bool(v) for v in quality['issues'].values()), 'Source quality issue')
    output.mkdir(parents=True, exist_ok=False)
    inference = output/'inference'
    inference.mkdir()
    for name in ('data.csv', 'manifest.json', 'quality.json'):
        shutil.copyfile(snapshot/name, inference/name)
    shutil.copyfile(raw, inference/'source.raw')
    c.write(inference/'freeze.json', dict(frozen_at=c.now(), retrieved_at=meta['retrieved_at'],
        csv_sha256=meta['csv_sha256'], manifest_sha256=c.sha(inference/'manifest.json'),
        source_sha256=meta['raw_sha256'], publication_certified=False,
        revision_versions_certified=False, scope='local_reproduction_only'))
    c.write(inference/'inventory.json', c.inventory(inference))
    checks = c.preflight(inference, c.CUTOFF, output/'preflight')
    replay = c.reproduce(output/'preflight', output/'preflight-reproduction')
    c.require(checks['rows'] == 52 and checks['first_date'] == '2026-09-01', 'Wrong inference window')
    expected = c.read(h.HANDOFF/'inference/preflight-checks.json')
    c.require(checks['base_close'] == expected['base_close'], 'Base differs from Teammate (Agent 1) snapshot')
    c.require(all(abs(a-b)<1e-12 for a,b in zip(checks['factors'], expected['factors'])),
              'Numerical input disagreement requires investigation')
    config = dict(author='jimmy', source_commit='f72d4b41f94a7bed970a2f97ff25a7e5928aae29',
        variant='jimmy_independent_20261113', model_key=c.KEY, model_sha256=h.MODEL_SHA,
        state_sha256=h.STATE_SHA, input_inventory_sha256=c.sha(inference/'inventory.json'),
        csv_sha256=checks['csv_sha256'], manifest_sha256=checks['manifest_sha256'],
        source_sha256=checks['source_sha256'], frozen_at=checks['frozen_at'],
        cutoff=c.CUTOFF, target='2026-11-20T21:00:00Z', status=c.STATUS,
        strict_agent3_certified=False, refit=False, assumptions=c.assumptions('submission'),
        calculator_sha256=c.sha(c.__file__), preflight_reproduced=replay['reproduced'],
        same_source_raw_as_teammate=checks['source_sha256']==expected['source_sha256'],
        numerical_factor_agreement_tolerance=1e-12)
    c.write(output/'execution-config.json', config)
    digest = c.canonical(config)
    (output/'execution-config.sha256').write_text(digest+'\n', encoding='utf-8')
    print(json.dumps(dict(config_sha256=digest, checks=checks, reproduction=replay,
        final_forecast_calculated=False, human_configuration_review='pending'), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'acquisition', 'snapshot', 'output'):
        parser.add_argument('--'+name, required=True)
    args = parser.parse_args()
    prepare(args.repository, args.acquisition, args.snapshot, args.output)
