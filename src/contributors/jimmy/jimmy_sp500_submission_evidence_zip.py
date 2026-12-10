"""Build local, inventoried r19 evidence archives; never assert human submission approval."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PUBLISHED = ROOT/'.tmp/r19-final-verification-f72d4b4'
VARIANT = PUBLISHED/'data/r19-jimmy-independent-20261113/variant'
COMMIT = 'f72d4b41f94a7bed970a2f97ff25a7e5928aae29'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2)+'\n', encoding='utf-8')


def build(stage):
    sys.path.insert(0, str(PUBLISHED))
    from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_disclosed as c
    from src.contributors.teammate_agent1 import teammate_agent1_sp500_r19_handoff as h
    h.verify_release()
    if stage == 'final':
        c.clock_guard(c.CUTOFF, 'submission')
        c.verify(VARIANT/'final')
        c.verify(VARIANT/'final-reproduction')
        if c.read(VARIANT/'final/result.json') != c.read(VARIANT/'final-reproduction/result.json'):
            raise ValueError('Offline reproduction mismatch')
        if not c.read(VARIANT/'execution-receipt.json')['offline_reproduction']['reproduced']:
            raise ValueError('Missing successful execution receipt')
    outroot = ROOT/'data/submission_packages/jimmy'
    outroot.mkdir(parents=True, exist_ok=True)
    name = 'sp500-r19-'+('PREPARATION-NOT-FINAL' if stage == 'preparation' else 'FINAL-FOR-HUMAN-REVIEW')
    folder = outroot/name
    if folder.exists():
        folder = outroot/(name+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    folder.mkdir(exist_ok=False)
    def copy(src, relative):
        dst = folder/relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    def tree(src, relative):
        shutil.copytree(src, folder/relative, ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ('execution-config.json','execution-config.sha256','human-configuration-review.json','original-state-comparison.json'):
        copy(VARIANT/name, name)
    tree(VARIANT/'inference','inference')
    tree(VARIANT/'preflight','preflight')
    tree(VARIANT/'preflight-reproduction','preflight-reproduction')
    tree(h.HANDOFF/'model','model')
    copy(Path(c.__file__), 'calculator.py')
    copy(h.HANDOFF/'requirements.txt', 'requirements.txt')
    copy(h.HANDOFF/'RIGHTS.md', 'source/PUBLISHED_RIGHTS_REVIEW.md')
    copy(ROOT/'.tmp/r19-clean-export-verification.json','source/source-revision.json')
    copy(ROOT/'src/contributors/jimmy/jimmy_sp500_r19_independent_input.py','source/jimmy_input_preparation.py')
    write(folder/'source/package-builder-identity.json', dict(
        repository_path='src/contributors/jimmy/jimmy_sp500_submission_evidence_zip.py',
        sha256=sha(Path(__file__))))
    copy(VARIANT/'execute_approved.py','source/execution_wrapper_review_copy.py')
    copy(ROOT/'submission/PEER_REVIEW_PROMPT.md','PEER_REVIEW_PROMPT.md')
    rehearsal = PUBLISHED/'data/r19-handoff/rehearsal'
    copy(rehearsal/'handoff-verification.json','verification/historical-rehearsal.json')
    copy(rehearsal/'reconstruction/independent_fit_check.json','verification/independent_fit_check.json')
    xml = PUBLISHED/'data/r19-handoff/software-tests.xml'
    root = ET.parse(xml).getroot()
    suites = list(root.iter('testsuite'))
    write(folder/'verification/software-tests.json', dict(
        tests=sum(int(x.get('tests',0)) for x in suites),
        failures=sum(int(x.get('failures',0)) for x in suites),
        errors=sum(int(x.get('errors',0)) for x in suites),
        skipped=sum(int(x.get('skipped',0)) for x in suites),
        original_junit_sha256=sha(xml), warnings='9 existing pandas/NumPy FutureWarnings',
        command='python -m pytest tests/agent3 tests/agent2/test_jimmy_sp500_minute_model_study.py -q -W ignore::DeprecationWarning --basetemp data/r19-handoff/software-tests',
        scope='Synthetic software fixtures; not a new market backtest',
        raw_xml_omitted='Private machine paths; this is an attributed extracted summary'))
    if stage == 'final':
        tree(VARIANT/'final','final')
        tree(VARIANT/'final-reproduction','final-reproduction')
        copy(VARIANT/'execution-receipt.json','execution-receipt.json')
    status = dict(stage=stage, assembled_at=datetime.now(timezone.utc).isoformat(),
        actual_final_execution_utc=(c.read(VARIANT/'final/environment.json')['calculated_at'] if stage=='final' else None),
        coursework_deadline_utc='2026-11-13T17:00:00Z',
        late_execution=(stage=='final' and c.utc(c.read(VARIANT/'final/environment.json')['calculated_at'])>c.utc('2026-11-13T17:00:00Z')),
        final_forecast_included=stage=='final', human_submission_approved=False,
        ready_for_submission=False, model_commit=COMMIT,
        source_assumptions='coursework_disclosed_source_assumptions; not strict Agent3 certification',
        blockers=(['Final forecast and offline reproduction pending'] if stage!='final' else [])+
                 (['Actual execution after coursework deadline; cannot represent timely submission evidence'] if stage=='final' and c.utc(c.read(VARIANT/'final/environment.json')['calculated_at'])>c.utc('2026-11-13T17:00:00Z') else [])+
                 ['Human result/submission review pending','Provider redistribution permission not established; local archive only',
                  'Final report/slides and assessor access must be checked separately'])
    write(folder/'PACKAGE_STATUS.json',status)
    (folder/'README.md').write_text('''# S&P 500 r19 evidence package

Read PACKAGE_STATUS.json first. This archive is local evidence for human review. It is not automatic permission to submit, distribute provider data or publish. Preparation archives contain no final point forecast. Final-review archives still require genuine human result review and a rights/access decision. Report and presentation are separate deliverables.

Model: Yahoo-specific frozen M5/V20 Ridge, alpha1, unpenalised intercept, 52 original matured labels; no November retraining. Information cutoff 13 November 2026 noon UTC; target official S&P DJI price-index close 20 November 2026 21UTC. Repository https://github.com/J111111111111111111/Agentic-Forecasting at commit '''+COMMIT+'''. The source revision receipt records a verified full remote-tree export; shell clone authentication failed.

## Reproduce offline

Use Python3.12.14, numpy2.5.4, pandas2.3.3, exchange-calendars4.13.2. With these installed, no account, AI subscription, API key or network is needed. requirements.txt is supplied for provisioning separately. From the extracted root:

    python verify_package.py
    python calculator.py reproduce --bundle preflight --output NEW_PREFLIGHT_REPLAY

For a final-review archive after the real cutoff only:

    python calculator.py reproduce --bundle final --output NEW_FINAL_REPLAY

Choose new output directories; the calculator refuses overwrite. Compare result.json exactly and read independent arithmetic flags and environment.json. Preflight verifies factors without computing the final forecast. Historical rehearsal expected5636.102236134191 is historical software evidence, not the November forecast. The execution_wrapper_review_copy.py is a provenance copy of the local runner, not the portable entry point; use calculator.py for replay.

## Source and rights limits

The independent Yahoo snapshot was retrieved and frozen on13November before cutoff. Its raw response hash and factor values match the Agent 1 teammate's; processed schema/manifest bytes differ. The exact separate identities are in execution-config.json. All52 historical publication statuses remain unknown. Receipt/freeze establishes possession of these bytes, not historical release/revision certification. Strict Agent3 remains unchanged and uncertified. Inputs are Yahoo proxies; final marking uses S&P DJI's official level. Hashes detect edits, not source truth or human identity.

Original snapshot/model manifests are preserved. This package contains source data for LOCAL review/reproduction; provider redistribution permission remains unresolved. No upload or UCL submission has occurred. Review PUBLISHED_RIGHTS_REVIEW.md and resolve permitted assessor transfer before sending. No secrets or raw private chat export is included.

The curated agent trace states actual actions/errors and is not a verbatim session transcript. Human configuration approval is preserved separately from pending result approval. Read PEER_REVIEW_PROMPT.md for the independent review task.
''',encoding='utf-8')
    (folder/'agent_trace.md').write_text('''# Curated agent tool-use trace — Jimmy

Written retrospective summary of actual tool calls recorded in local Codex on13November2026. Not a full chat transcript or fabricated screenshot. Significant goal: verify the group's selected frozen Yahoo model, prepare pre-cutoff inputs, calculate only after noon and check independently. Permitted tools: connected GitHub, local Python and authorised Agent1 Yahoo acquisition. No retraining of the final state, protected heldout evaluation, publication or submission.

1. Source inspection: Codex read the user execution protocol, AGENTS/PROJECT_STATE, PR18, group decision, handoff README/rights and executable source. GitHub confirmed merge f72d4b41f94a7bed970a2f97ff25a7e5928aae29.
2. Source acquisition correction: shell clone failed sandbox networking then repository authentication. Connected immutable Git tree/file reads provided a separate export. All914 file blobs matched remote Git SHA1 identities; no unverified cached source was substituted. See source/source-revision.json.
3. Model check: `python -m src.contributors.teammate_agent1.teammate_agent1_sp500_r19_handoff verify` passed exact state/model hashes. Original Jimmy training/end_states selected record equalled reconstructed full record, including52 origins and scaler. See original-state-comparison.json.
4. Historical verification: `handoff rehearse` reconstructed only original52 matured labels; expected historical forecast5636.102236134191 matched and replay passed. It was a permitted original-fit verification, not final-model updating or final-point calculation. See verification/historical-rehearsal.json and independent_fit_check.json.
5. Software check: requested Agent3/r19 synthetic boundary tests ran:98 passed, nine FutureWarnings. See verification/software-tests.json. Synthetic fixtures do not establish financial forecasting accuracy.
6. Actual source acquisition: Agent1 CLI `--root ACQUISITION fetch sp500_price --start 2026-09-01 --end 2026-11-12 --partition inference`. First sandbox attempt failed; one authorised network retry succeeded at02:30UTC. Inspected manifest, CSV and quality:52 complete sessions, baseline7592.39990234375, no numerical/calendar issues; publication availability unknown.
7. Preparation correction: published freeze-input resolved a V2 root-relative raw_path against the snapshot folder and failed. Jimmy's isolated preparation utility resolved against the declared acquisition root and verified exact hashes without altering original bytes/model/strict Agent3. Frozen02:31:41UTC. Existing published calculator preflight and independent Decimal factor arithmetic passed, M5 .03245562762147913, V20 .014112413080974374; offline preflight replay matched. See preflight and source/jimmy_input_preparation.py.
8. Recommendation and human control: use the unchanged approved Yahoo fitted state with this independently frozen input identity because exact Teammate (Agent 1) transfer was unavailable; its raw bytes/factors match. Source-timing uncertainty remains. Jimmy explicitly approved canonical configuration31e4c6032c146d0a228822aa0706a52c2bfcad10704fb9ba0bd6eb66f327a19e after being shown identity and limitations. See human-configuration-review.json. No approval of an uncalculated result was inferred.
9. Timing check: a guarded pre-noon invocation refused with Cannot calculate before cutoff and generated no final result. Final execution/replay may only occur after the real noon cutoff. If final/ exists in this archive, actual execution time is recorded in final/environment.json and execution-receipt.json; otherwise this trace proves preparation only. A one-time local follow-up is scheduled to execute the approved configuration.

Final outcome was never requested. Historical Yahoo versions remain unverified; independent arithmetic is not source certification. Post-execution human result/submission review and distribution rights remain separate.
''',encoding='utf-8')
    (folder/'verify_package.py').write_text('''"""Read-only byte inventory verification; no forecast or network."""
import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parent
expected=json.loads((root/'inventory.json').read_text())
for name,digest in expected.items():
    p=(root/name).resolve()
    assert p.is_relative_to(root), 'Unsafe path'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, 'Hash mismatch: '+name
print('Verified',len(expected),'inventoried files')
print(json.loads((root/'PACKAGE_STATUS.json').read_text()))
''',encoding='utf-8')
    # Fail rather than publish private paths in any text artifact.
    for p in folder.rglob('*'):
        if not p.is_file(): continue
        text=p.read_text(encoding='utf-8',errors='ignore')
        if any(token in text for token in ('C:\\Users\\', 'C:/Users/', '/Users/Jimmy/')):
            raise ValueError('Private machine path found: '+str(p.relative_to(folder)))
    items={p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}
    write(folder/'inventory.json',items)
    archive=folder.with_suffix('.zip')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file(): z.write(p,p.relative_to(folder).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for name,digest in items.items(): assert hashlib.sha256(z.read(name)).hexdigest()==digest
    archive.with_suffix('.zip.sha256').write_text(sha(archive)+'  '+archive.name+'\n',encoding='utf-8')
    print(json.dumps(dict(zip=str(archive),sha256=sha(archive),files=len(items)+1,status=status),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=('preparation','final'),required=True)
    build(parser.parse_args().stage)
