import numpy as np
import pytest

from ways import nearest_neighbours, regression


def test_nearer_neighbours_count_more():
    # the 3 nearest to 0 are b at distance 1 and a at distances 4 and 5. Two votes of 1/4 and 1/5 are
    # 0.45 together, and one vote of 1/1 is 1. So b wins against two a.
    rows = np.array([[1.0], [4.0], [-5.0], [90.0]])
    model = nearest_neighbours(3).fit(rows, np.array(["b", "a", "a", "c"]))
    assert model.predict([[0.0]]).tolist() == ["b"]


def test_a_huge_brake_leaves_only_guessing():
    # three characters come equally often. When the weights can't grow, each one gets 1 of 3.
    rows = np.array([[0.0], [5.0], [10.0]])
    model = regression(1e9).fit(rows, np.array(["a", "b", "c"]))
    assert model.predict_proba([[0.0]])[0] == pytest.approx([1 / 3] * 3, abs=1e-4)


def test_regression_learns_what_a_weak_brake_allows():
    rows = np.array([[-5.0], [-4.0], [4.0], [5.0]])
    model = regression(0.1).fit(rows, np.array(["a", "a", "b", "b"]))
    assert model.predict([[-1.0], [1.0]]).tolist() == ["a", "b"]
