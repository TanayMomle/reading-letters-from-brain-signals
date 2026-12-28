import numpy as np
import pandas as pd
import pytest

from look_back import alike, faded, letter_patterns, right_by, switch_off


def test_letter_patterns():
    # a is 1, 3 and b is 5, 7 on average. The average of both is 3, 5.
    rows = np.array([[0.0, 2.0], [2.0, 4.0], [5.0, 7.0]])
    patterns = letter_patterns(rows, np.array(["a", "a", "b"]))
    assert patterns.loc["a"].tolist() == [-2, -2]
    assert patterns.loc["b"].tolist() == [2, 2]


def test_alike_is_1_for_the_same_shape_and_minus_1_for_the_opposite():
    one = pd.DataFrame([[1.0, 2.0, 3.0], [1.0, 2.0, 3.0]], index=["a", "b"])
    other = pd.DataFrame([[2.0, 4.0, 6.0], [3.0, 2.0, 1.0]], index=["a", "b"])
    assert alike(one, other).tolist() == pytest.approx([1, -1])


def test_faded_needs_three_quarters():
    # 40 to 10 is exactly three quarters less, 40 to 11 is not enough
    assert faded([40, 40, 40], [10, 11, 80]).tolist() == [0]


def test_switch_off():
    # 1 try, 2 pieces, 3 electrodes. The original stays as it is.
    rows = np.array([[1, 2, 3, 4, 5, 6]])
    assert switch_off(rows, [1], 3).tolist() == [[1, 0, 3, 4, 0, 6]]
    assert rows.tolist() == [[1, 2, 3, 4, 5, 6]]


def test_right_by():
    guesses = pd.DataFrame({
        "character": ["a", "b", "a", "b"], "guess": ["a", "a", "b", "b"],
        "guess_with_earlier_new_days": ["a", "b", "a", "b"],
        "guess_repaired": [None, None, "a", "a"], "guess_only_new": [None, None, "b", "b"]})
    table = right_by(guesses, ["character"])
    # tries, nothing learned, also the new days before, later tries, nothing learned in these, repaired, only new
    assert table.loc["a"].tolist() == [2, 1, 2, 1, 0, 1, 0]
    assert table.loc["b"].tolist() == [2, 1, 2, 1, 1, 0, 1]
