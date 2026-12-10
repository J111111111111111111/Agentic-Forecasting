"""Synthetic isolation tests, no financial holdout access."""
import copy
import pandas as pd
import pytest

from src.contributors.jimmy.jimmy_sp500_factor_policy_training import predict_examples


def examples():
    days = pd.date_range('2010-01-01', periods=75, freq='7D', tz='UTC')
    return [dict(origin=t, target_time=t + pd.Timedelta(days=7),
                 label_available_at=t + pd.Timedelta(days=7, hours=1),
                 feature_available_at=[str(t)], base=100., actual=101.,
                 x=[i / 100], y=(i % 3 - 1) / 100) for i, t in enumerate(days)]


def test_frozen_coefficients_ignore_later_labels_and_fit_once():
    data = examples()
    start = data[60]['origin']
    original, audit = predict_examples(data, start, 'frozen')
    altered = copy.deepcopy(data)
    for row in altered:
        if row['label_available_at'] > start:
            row['y'] = 0.9
    changed, later_audit = predict_examples(altered, start, 'frozen')
    assert original.predicted.tolist() == changed.predicted.tolist()
    assert len(audit) == len(later_audit) == 1
    assert pd.Timestamp(audit[0]['latest_label_available']) <= start


def test_refit_uses_matured_labels_and_matches_frozen_at_first_origin():
    data = examples()
    start = data[60]['origin']
    fixed, _ = predict_examples(data, start, 'frozen')
    refit, audit = predict_examples(data, start, 'weekly_refit')
    assert fixed.predicted.iloc[0] == refit.predicted.iloc[0]
    assert len(audit) == len(refit)
    assert all(pd.Timestamp(a['latest_label_available']) <= pd.Timestamp(a['origin']) for a in audit)
    with pytest.raises(ValueError, match='Unsupported'):
        predict_examples(data, start, 'invalid')
