"""Access gates tested without opening financial data."""
from pathlib import Path
import pytest
import src.contributors.jimmy.jimmy_sp500_combined80_walkforward as experiment


def test_final_test_refused_before_filesystem_access(monkeypatch):
    def forbidden(*args):
        raise AssertionError('No file may be opened')
    monkeypatch.setattr(experiment,'digest',forbidden)
    with pytest.raises(ValueError,match='final test refused'):
        experiment.load_development_partition(Path('unused'),'test',{})


def test_validation_path_cannot_point_at_test(monkeypatch):
    def forbidden(*args):
        raise AssertionError('No file may be opened')
    monkeypatch.setattr(experiment,'digest',forbidden)
    with pytest.raises(ValueError,match='Unexpected partition path'):
        experiment.load_development_partition(Path('unused'),'validation',dict(csv='protected/test/data.csv'))
