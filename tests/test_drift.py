import numpy as np
import pytest

from drift import block_averages, change, change_by_chance


def test_block_averages():
    # 3 tries, 2 time steps, 1 electrode
    signals = np.array([[[1.0], [3.0]], [[5.0], [7.0]], [[10.0], [20.0]]])
    averages = block_averages(signals, [4, 4, 9])
    assert averages.index.tolist() == [4, 9]
    assert averages[0].tolist() == [4, 15]


def test_change_counts_up_and_down_the_same():
    # changes of 2 and 4 give 3 on average. The average before is 15, and 3 is 20 percent of 15.
    assert change([10, 20], [12, 16]) == pytest.approx((3, 20))


def test_change_by_chance_compares_tries_of_the_same_block():
    # block 1: tries 10 and 12 differ by 2, which is 20 percent of 10.
    # block 2: tries 20 and 20 differ by 0. The average is 1, and 10 percent.
    signals = np.array([10.0, 12, 20, 20]).reshape(4, 1, 1)
    assert change_by_chance(signals, [1, 1, 2, 2]) == pytest.approx((1, 10))
