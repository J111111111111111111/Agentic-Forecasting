import numpy as np
import pandas as pd
import pytest
from src.agent2.models import ReturnModel
from src.contributors.jimmy.jimmy_sp500_recent_weighted_ridge import fit_weighted,predict,eligible,bootstrap


def test_uniform_weighting_matches_existing_ridge():
    x=np.array([[0.],[1.],[3.],[4.],[7.]])
    y=np.array([.01,-.02,.04,.03,.01])
    state=fit_weighted(x,y,[0,1,2,3,4],None)
    original=ReturnModel('ridge',1).fit(x,y)
    assert np.allclose([predict(state,row) for row in x],original.predict(x))


def test_weighted_solution_matches_augmented_least_squares():
    x=np.array([[1.],[2.],[4.],[5.]])
    y=np.array([.1,-.2,.3,.2]);ages=np.array([180.,90.,30.,0.])
    state=fit_weighted(x,y,ages,91)
    w=np.exp2(-ages/91);w=w/w.sum()*len(w)
    z=(x-state['mean'])/state['scale']
    design=np.column_stack([np.ones(len(x)),z])
    augmented=np.vstack([np.sqrt(w)[:,None]*design,[0.,1.]])
    target=np.r_[np.sqrt(w)*y,0.]
    answer=np.linalg.lstsq(augmented,target,rcond=None)[0]
    assert np.allclose([state['intercept'],state['coefficients'][0]],answer)
    assert state['effective_n']<len(x)


def test_negative_ages_and_future_labels_refused():
    with pytest.raises(ValueError):fit_weighted([[1],[2],[3]],[1,2,3],[0,0,-1],91)
    t=pd.Timestamp('2026-01-01T00:00:00Z')
    data=[dict(origin=t-pd.Timedelta(days=7),label_available_at=t+pd.Timedelta(hours=1))]
    assert not eligible(data,t)


def test_paired_interval_constant_and_deterministic():
    assert np.allclose(bootstrap([-1.,-1.,-1.],2),[-1.,-1.])
    data=[-2.,1.,.1,-.3,2.,1.]
    assert bootstrap(data,3)==bootstrap(data,3)
    with pytest.raises(ValueError):bootstrap([float('nan'),1],2)
