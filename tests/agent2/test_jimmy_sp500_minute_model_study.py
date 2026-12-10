"""Boundary and frozen-state checks for Jimmy's new r19 study."""
import json
import numpy as np
import pandas as pd
import pytest
from src.contributors.jimmy import jimmy_sp500_minute_model_study as study


def examples(n=170):
    origins=pd.date_range('2020-01-03T12:00Z',periods=n,freq='W-FRI')
    return [dict(origin=o,label_available_at=o+pd.Timedelta(days=7,hours=10),
                 x=[i/1000],y=.002+i/100000) for i,o in enumerate(origins)]


def test_maturity_and_windows():
    es=examples(); cutoff=es[-1]['origin']
    expanded=study.train_rows(es,cutoff,'expanding')
    rolling=study.train_rows(es,cutoff,'rolling')
    two=study.train_rows(es,cutoff,'two_year')
    assert len(expanded)==168 and len(rolling)==156
    assert all(t['label_available_at']<=cutoff for t in expanded)
    assert all(t['origin']>=cutoff-pd.DateOffset(years=2) for t in two)


def test_minimum_not_relaxed_and_no_change():
    es=examples(52)
    with pytest.raises(ValueError,match='Insufficient matured'):
        study.fit_state(study.CANDIDATES[3],es[:51],es[-1]['origin'])
    state=study.fit_state(study.CANDIDATES[0],es,es[-1]['label_available_at'])['state']
    assert study.forecast(state,[.01],1234.5)==1234.5


def test_fixed_state_arithmetic_and_shrinkage():
    es=examples(60)
    state=study.fit_state(study.CANDIDATES[3],es,es[-1]['label_available_at'])['state']
    original=study.forecast(state,[.03],5000)
    half=study.forecast(state,[.03],5000,.5)
    assert half==pytest.approx(5000+.5*(original-5000))
    saved=json.dumps(state,sort_keys=True)
    for e in es:e['y']=999
    assert study.forecast(state,[.03],5000)==original
    assert json.dumps(state,sort_keys=True)==saved


def test_validation_requires_completed_training_before_data_access(tmp_path,monkeypatch):
    monkeypatch.setattr(study,'checked',lambda root:{})
    monkeypatch.setattr(study,'frame_for',lambda *a:pytest.fail('Data opened before stage guard'))
    with pytest.raises(FileNotFoundError):study.stage(tmp_path,'validation')


def test_heldout_stages_do_not_call_fit(tmp_path,monkeypatch):
    parts=dict(training=dict(start='2024-01-02',end='2025-01-02'),
               validation=dict(start='2025-01-03',end='2025-03-01'),test=dict(start='2025-03-02',end='2025-06-01'))
    monkeypatch.setattr(study,'checked',lambda root:dict(partitions=parts))
    spec=study.CANDIDATES[0]
    monkeypatch.setattr(study,'CANDIDATES',[spec])
    state=dict(state=dict(intercept=0,mean=[0],scale=[1],coefficients=[0]),n_train=52,latest_label='2025-01-02T22:00Z')
    train=tmp_path/'training';train.mkdir()
    study.save(train/'end_states.json',{s+'/no_change':state for s in study.SOURCES})
    study.save(train/'results.json',{})
    study.save(train/'complete.json',dict(results_sha256=study.digest(train/'results.json'),states_sha256=study.digest(train/'end_states.json')))
    monkeypatch.setattr(study,'frame_for',lambda *a:None)
    def fake_examples(frame,factor):
        return [dict(origin=pd.Timestamp('2025-01-10T12:00Z'),target_time=pd.Timestamp('2025-01-17T21:00Z'),
                     actual=101,base=100,x=[.01],feature_available_at=['2025-01-09T22:00Z'])],[]
    monkeypatch.setattr(study,'examples_for',fake_examples)
    monkeypatch.setattr(study,'fit_state',lambda *a:pytest.fail('Fit called during validation'))
    study.stage(tmp_path,'validation')
    result=study.read(tmp_path/'validation'/'results.json')
    assert result['matched_origins']==1 and result['fit_performed'] is False
