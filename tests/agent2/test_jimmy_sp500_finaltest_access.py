import pytest
from src.contributors.jimmy.jimmy_sp500_finaltest_evaluation import load_test,evaluate


def test_missing_authorisation_refused_before_filesystem_access():
    with pytest.raises(ValueError,match='authorisation'):
        load_test({},False)
    with pytest.raises(ValueError,match='authorisation'):
        evaluate('unused',False)


def test_wrong_partition_refused_before_filesystem_access():
    with pytest.raises(ValueError,match='Exact test path'):
        load_test({'csv':'training/data.csv'},True)
