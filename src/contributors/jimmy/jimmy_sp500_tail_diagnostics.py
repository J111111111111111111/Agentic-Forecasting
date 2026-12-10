"""Training-only tail diagnosis and one fixed shrinkage check; no holdout access."""
import json
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from src.agent2.data import load_snapshot
from src.agent2.factors import factor_at
from src.contributors.jimmy.jimmy_sp500_factor_policy_training import CONFIG, score


def run():
    out = Path('data/research/jimmy/2026-11-02-sp500-tail-diagnostics-r04')
    out.mkdir(parents=True, exist_ok=False)
    protocol = dict(author='Jimmy', training_only=True, shrinkage=0.5,
                    candidate='Base + 0.5 * (frozen momentum5 Ridge forecast - base)',
                    rationale='Estimation uncertainty motivates one fixed reduction toward unchanged price',
                    gates=['Lower MAPE', 'Maximum APE no worse', 'Worst-decile mean APE no worse'],
                    stopping_rule='One fixed candidate only; no search over weights or volatility thresholds',
                    diagnostic='Top 10 Ridge errors; conditions use only as-of momentum/volatility',
                    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out/'protocol.json').write_text(json.dumps(protocol, indent=2))
    cfg = json.loads(CONFIG.read_text())
    frame, report = load_snapshot(cfg['datasets']['price'], cfg['access'], cfg['timing'])
    source = Path('data/research/jimmy/2026-11-02-sp500-factor-policy-training-r03/momentum5_frozen_predictions.csv')
    predictions = pd.read_csv(source)
    pre = frame[frame.available_time < pd.Timestamp('2015-01-02T12:00:00Z')]
    historical_vols = [factor_at(pre, t, dict(kind='volatility', lookback=20))[0]
                       for t in pre.available_time.iloc[20:]]
    threshold = float(np.quantile(historical_vols, .75))
    predictions['momentum5'] = [factor_at(frame, pd.Timestamp(t), dict(kind='momentum',lookback=5))[0] for t in predictions.origin]
    predictions['vol20'] = [factor_at(frame, pd.Timestamp(t), dict(kind='volatility',lookback=20))[0] for t in predictions.origin]
    predictions['high_volatility'] = predictions.vol20 > threshold
    predictions['ridge_ape'] = 100 * abs(predictions.predicted-predictions.actual)/predictions.actual
    predictions['base_ape'] = 100 * abs(predictions.benchmark-predictions.actual)/predictions.actual
    predictions['shrunk'] = predictions.benchmark + .5 * (predictions.predicted-predictions.benchmark)
    top = predictions.nlargest(10,'ridge_ape')
    groups = {str(high):dict(n=len(g), ridge_mape=float(g.ridge_ape.mean()), benchmark_mape=float(g.base_ape.mean()))
              for high,g in predictions.groupby('high_volatility')}
    baseline, original, shrunk = [score(predictions,c) for c in ('benchmark','predicted','shrunk')]
    gates = dict(lower_mape=shrunk['mape'] < baseline['mape'],
                 max_not_worse=shrunk['worst_ape'] <= baseline['worst_ape'],
                 tail_not_worse=shrunk['mean_worst_decile_ape'] <= baseline['mean_worst_decile_ape'])
    summary = dict(protocol=protocol, input_report=report, source_predictions_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                   threshold_pre2015_vol75=threshold, group_results=groups,
                   top10_high_volatility=int(top.high_volatility.sum()), top10_negative_momentum=int((top.momentum5<0).sum()),
                   baseline=baseline, original=original, shrinkage=shrunk, gates=gates,
                   candidate_eligible=all(gates.values()), validation_test_opened=False)
    predictions.to_csv(out/'training_diagnostics.csv',index=False)
    top.to_csv(out/'top10_training_errors.csv',index=False)
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k not in ('protocol','input_report')},indent=2))


if __name__=='__main__':
    run()
