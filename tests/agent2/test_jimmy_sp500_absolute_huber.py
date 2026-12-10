"""Independent small-sample arithmetic and boundary checks for r11 solvers."""
import itertools
import numpy as np
import pandas as pd
import pytest

from src.contributors.jimmy.jimmy_sp500_absolute_huber import fit, predict, lad, huber
from src.agent2.backtesting import eligible_training


def test_lad_matches_exhaustive_line_vertices_and_ape_identity():
    # An optimum in this full-rank two-parameter LAD problem occurs at
    # an intersection of two residual-zero lines. Independent enumeration.
    rng = np.random.default_rng(11)
    for _ in range(12):
        z = np.arange(9, dtype=float)-4
        y = rng.normal(.01, .05, 9); w = 1/(1+y)
        a, b, audit = lad(z, y, w)
        candidates = []
        for i, j in itertools.combinations(range(len(z)), 2):
            slope = (y[j]-y[i])/(z[j]-z[i])
            intercept = y[i]-slope*z[i]
            candidates.append(w@abs(y-intercept-slope*z))
        assert w@abs(y-a-b*z) == pytest.approx(min(candidates), abs=2e-10)
        assert audit['objective_gap_bound'] <= 1e-11
        base = np.arange(9)+100.
        assert np.mean(100*abs(base*(1+a+b*z)-base*(1+y))/(base*(1+y))) == pytest.approx(100*np.mean(w*abs(a+b*z-y)))


def test_huber_matches_squared_solution_inside_threshold():
    z = np.arange(11, dtype=float)-5
    y = .0001+.0002*z
    for alpha in (0., 1.):
        a, b, audit = huber(z, y, alpha)
        expected_b = (z@(y-y.mean()))/(z@z+alpha)
        assert [a, b] == pytest.approx([y.mean(), expected_b], abs=1e-10)
        assert audit['gradient_max'] <= 1e-10


def test_huber_contamination_and_independent_finite_difference():
    z = np.arange(21, dtype=float)-10; y = .002*z
    y[-1] += .5
    a, b, audit = huber(z, y, 1)
    def obj(t):
        residual = abs(y-t[0]-t[1]*z)
        return sum(.5*r*r if r <= .01 else .01*(r-.005) for r in residual)+.5*t[1]**2
    theta = np.array([a,b]); h = 1e-7
    gradient = [(obj(theta+np.eye(2)[i]*h)-obj(theta-np.eye(2)[i]*h))/(2*h) for i in range(2)]
    assert max(abs(np.array(gradient))) < 1e-7
    ols = np.linalg.lstsq(np.column_stack([np.ones(21), z]), y, rcond=None)[0]
    assert abs(b-.002) < abs(ols[1]-.002)  # synthetic robustness only


def test_degenerate_feature_and_bad_labels():
    for name in ('mape_lad','huber1','huber0'):
        state = fit(name, [[2.]]*5, [.01,.02,.03,.04,.05])
        assert predict(state, [2.]) == pytest.approx(.03, abs=1e-8)
        assert state['coefficients'] == [0.]
        with pytest.raises(ValueError): fit(name, [[1.],[2.],[3.]], [.1,-1,.2])
        with pytest.raises(ValueError): fit(name, [[1.],[np.nan],[3.]], [.1,.2,.3])


def test_only_matured_labels_enter_fold():
    origin = pd.Timestamp('2020-01-17T12:00:00Z')
    examples = [dict(origin=origin-pd.Timedelta(days=7),label_available_at=origin+pd.Timedelta(hours=9)),
                dict(origin=origin-pd.Timedelta(days=14),label_available_at=origin-pd.Timedelta(days=6))]
    assert eligible_training(examples, origin, dict(kind='expanding')) == [examples[1]]
