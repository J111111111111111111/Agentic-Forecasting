import pandas as pd
import pytest
from src.contributors.jimmy.jimmy_sp500_prospective_forecasts import calendar,target_day,fit_states


def test_targets_follow_exchange_sessions_and_holiday_rule():
    cal=calendar('2026-01-01','2027-01-01')
    assert target_day(cal,'2026-11-02','next_trading_day')=='2026-11-03'
    assert target_day(cal,'2026-11-02','seven_calendar_days')=='2026-11-09'
    assert target_day(cal,'2026-11-20','next_trading_day')=='2026-11-23'
    assert target_day(cal,'2026-11-19','seven_calendar_days')=='2026-11-25'
    with pytest.raises(ValueError):target_day(cal,'2026-11-02','bad')


def test_future_labels_cannot_change_frozen_fit():
    cutoff=pd.Timestamp('2026-01-01T22:15Z')
    rows=[dict(origin=cutoff-pd.Timedelta(days=200-i),label_available_at=cutoff-pd.Timedelta(days=199-i),
               x=[i/1000],y=(i%5-2)/1000) for i in range(110)]
    a=fit_states(rows,cutoff)
    rows.append(dict(origin=cutoff-pd.Timedelta(days=1),label_available_at=cutoff+pd.Timedelta(days=1),x=[99],y=9))
    assert fit_states(rows,cutoff)==a
