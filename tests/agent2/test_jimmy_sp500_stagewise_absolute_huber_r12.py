import numpy as np
import pytest
from src.contributors.jimmy import jimmy_sp500_stagewise_absolute_huber_r12 as m

def test_mape_identity_and_asymmetric_weighted_constant():
    x=np.zeros((5,1)); y=np.array([-.8,-.1,0,.1,.2])
    s=m.fit('mape_lad',x,y)
    assert s['intercept']==-.8
    f=m.predict(s,[0]); b=100; a=b*(1+y)
    assert np.allclose(100*abs(b*(1+f)-a)/a,100*abs(f-y)/(1+y))

def test_lad_exact_line_and_exhaustive_vertex_optimum():
    z=np.array([-2.,-1,0,1,2]); y=np.array([-.03,.01,.02,.04,.6]); w=1/(1+y)
    a,b,audit=m.lad(z,y,w)
    losses=[]
    for i in range(len(y)):
        for j in range(i):
            slope=(y[i]-y[j])/(z[i]-z[j]); intercept=y[i]-slope*z[i]
            losses.append(w@abs(y-intercept-slope*z))
    assert abs(w@abs(y-a-b*z)-min(losses))<1e-9
    a,b,_=m.lad(z,.02+.003*z,np.ones(5))
    assert np.allclose([a,b],[.02,.003],atol=1e-9)

def test_huber_gradient_and_outlier_robustness():
    z=np.linspace(-1,1,101); y=.002+.003*z; y[-1]=1
    a,b,audit=m.huber(z,y,1)
    grad=-np.column_stack([np.ones(len(y)),z]).T@np.clip(y-a-b*z,-.01,.01)+[0,b]
    assert max(abs(grad))<=1e-10
    assert abs(a-.002)<.001

def test_invalid_return_and_maturity():
    with pytest.raises(ValueError): m.fit('mape_lad',[[1],[2],[3]],[-1,0,.1])
    from pandas import Timestamp
    examples=[dict(origin=Timestamp('2020-01-01Z'.replace('01Z','01T00:00Z')),label_available_at=Timestamp('2020-01-10T00:00Z'))]
    assert m.eligible_training(examples,Timestamp('2020-01-09T00:00Z'),dict(kind='expanding'))==[]

def test_training_loader_refuses_protected_before_read(monkeypatch):
    from src.agent2.data import load_snapshot
    monkeypatch.setattr(m.pd,'read_csv',lambda *a,**k:pytest.fail('protected CSV accessed'))
    with pytest.raises(ValueError,match='Protected'):
        load_snapshot(dict(csv='validation/data.csv',manifest='validation/manifest.json'),dict(partition='training',authorised=True),'exploratory')

def test_validation_cannot_start_before_training_marker(monkeypatch,tmp_path):
    monkeypatch.setattr(m,'ROOT',tmp_path)
    monkeypatch.setattr(m,'checked',lambda:None)
    monkeypatch.setattr(m,'validation_frame',lambda:pytest.fail('validation opened before training'))
    with pytest.raises(AssertionError): m.validate_stage()

def test_validation_records_never_fit(monkeypatch):
    monkeypatch.setattr(m,'fit',lambda *a:pytest.fail('fitting during fixed-state scoring'))
    from pandas import Timestamp
    e=dict(origin=Timestamp('2020-01-31T12:00Z'),target_time=Timestamp('2020-02-07T21:00Z'),feature_available_at=['2020-01-30T22:00Z'],base=100.,actual=102.,y=.02,x=[.01])
    s=dict(intercept=.005,mean=[0.],scale=[1.],coefficients=[.1])
    rows=m.records(e,{'fixed':s})
    assert rows[0]['predicted']==pytest.approx(100.6)
