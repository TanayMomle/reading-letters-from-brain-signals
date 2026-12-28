import numpy as np
import pytest

from days import days_between
from several_days import examples, learn


def test_days_between():
    # 9 December to 6 January: 22 days to the end of the year and 6 more
    assert days_between("t5.2019.12.09", "t5.2020.01.06") == 28


def test_each_try_comes_nine_times_with_its_own_name():
    # one electrode that is always on in try 1 and always off in try 2, so copies look the same
    even = np.stack([np.ones((201, 1)), np.zeros((201, 1))]).astype(np.float32)
    rows, characters, weights = examples(even, np.array(["a", "b"]), weight=3)
    assert rows.shape == (18, 10)
    assert characters.tolist() == ["a", "b"] * 9
    assert np.allclose(rows[characters == "a"], 1) and np.allclose(rows[characters == "b"], 0)
    assert weights.tolist() == [3] * 18


def test_weight_three_is_the_same_as_three_examples():
    old = np.array([[0.0], [2.0]]), np.array(["a", "b"]), np.array([1, 1])
    new = np.array([[1.0]]), np.array(["a"]), np.array([3])
    once = np.array([[1.0]]), np.array(["a"]), np.array([1])
    weighted, repeated = learn([old, new]), learn([old, once, once, once])
    assert weighted.predict_proba([[0.5]]) == pytest.approx(repeated.predict_proba([[0.5]]), abs=1e-3)
    # and the weight does change something
    assert abs(weighted.predict_proba([[0.5]]) - learn([old, once]).predict_proba([[0.5]])).max() > 0.01
