import numpy as np
import pytest

from picture import average_curve, most_different


def test_average_curve():
    # two tries, 3 steps, 1 electrode. The averages are 1, 3 and 2 spikes in 0.01 seconds, so 100,
    # 300 and 200 per second. With a window of 2 steps this gives 200 and 250.
    tries = np.array([[[0], [4], [1]], [[2], [2], [3]]])
    assert average_curve(tries, window=2) == pytest.approx(np.array([[200], [250]]))


def test_most_different_electrodes():
    # 2 time steps, 3 electrodes. Between the two curves electrode 0 differs by 1, electrode 1 by 5
    # and electrode 2 by 3.
    curves = [np.array([[1, 0, 3], [1, 0, 3]]), np.array([[2, 5, 0], [0, 5, 0]])]
    assert most_different(curves, 2).tolist() == [1, 2]
