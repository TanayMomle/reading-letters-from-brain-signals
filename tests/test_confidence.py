import numpy as np
import pytest

from confidence import best_factor, groups, penalty, to_percent


def test_points_become_percent():
    # e to log 3 is 3 and e to 0 is 1, so the shares are 3/4 and 1/4. Twice the points give 9/10 and 1/10.
    points = np.array([[np.log(3), 0.0]])
    assert to_percent(points)[0] == pytest.approx([0.75, 0.25])
    assert to_percent(points, 2)[0] == pytest.approx([0.9, 0.1])


def test_penalty_is_the_average_logarithm():
    # the right character got 3/4 in the first try and 1/4 in the second
    points = np.array([[np.log(3), 0.0], [np.log(3), 0.0]])
    assert penalty(points, np.array([0, 1])) == pytest.approx(-(np.log(0.75) + np.log(0.25)) / 2)


def test_best_factor_makes_the_model_as_sure_as_it_is_right():
    # it always says 3/4 but is right in 9 of 10 tries. 9/10 needs the points log 9, which is twice log 3.
    points = np.tile([np.log(3), 0.0], (10, 1))
    assert best_factor(points, np.array([0] * 9 + [1])) == pytest.approx(2, abs=1e-3)


def test_groups():
    sure = np.array([0.3, 0.5, 0.58, 0.95, 1.0])
    right = np.array([False, True, False, True, True])
    table = groups(sure, right)
    # 0.3 is alone below 50. 0.5 and 0.58 are together with 54 on average and 1 of 2 right.
    assert [group["tries"] for group in table] == [1, 2, 0, 0, 0, 2]
    assert (table[1]["average_sure"], table[1]["right_of_100"]) == (54.0, 50.0)
    assert (table[5]["average_sure"], table[5]["right_of_100"]) == (97.5, 100.0)
