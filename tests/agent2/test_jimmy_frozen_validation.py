"""Synthetic checks only; never open financial validation/test data."""
import numpy as np
import pandas as pd
from src.agent2.models import ReturnModel
from src.agent2.factors import factor_at
from src.contributors.jimmy.jimmy_sp500_frozen_ridge_validation import restore, bootstrap


def test_frozen_state_transfer_does_not_fit(monkeypatch):
    model = ReturnModel('ridge', 1).fit([[.01], [.02], [-.01]], [.02, .01, -.01])
    state = model.state()
    expected = model.predict([[.03]])
    def forbidden(*args, **kwargs):
        raise AssertionError('Validation must not fit')
    monkeypatch.setattr(ReturnModel, 'fit', forbidden)
    assert np.allclose(restore(state).predict([[.03]]), expected)
    assert restore(state).state()['coefficients'] == state['coefficients']


def test_paired_block_bootstrap_preserves_constant_difference():
    assert bootstrap(np.full(24, -.5), 8, 100) == [-.5, -.5]
    assert bootstrap(np.zeros(24), 4, 100) == [0, 0]


def test_future_validation_prices_cannot_change_origin_feature():
    dates = pd.date_range('2020-01-01T21:00:00Z', periods=9, freq='D')
    frame = pd.DataFrame({'event_time': dates, 'available_time': dates + pd.Timedelta(hours=1),
                          'value': np.arange(100., 109.), 'calendar_ordinal': np.arange(9)})
    origin = pd.Timestamp('2020-01-07T12:00:00Z')
    definition = {'kind': 'momentum', 'lookback': 5, 'max_staleness_days': 4}
    original = factor_at(frame, origin, definition)
    frame.loc[frame.available_time > origin, 'value'] = 999999.
    assert factor_at(frame, origin, definition) == original
