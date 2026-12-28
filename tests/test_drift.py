from datetime import datetime

import numpy as np
import pytest

from drift import block_averages, change, change_by_chance, compare, halved_or_doubled, start_times
from load import read_file
from small_file import make_small_file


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


def test_halved_or_doubled():
    # 10 to 5 is half, 10 to 20 is double, 10 to 6 and 10 to 19 are neither
    assert halved_or_doubled([10, 10, 10, 10], [5, 20, 6, 19]) == 2


def test_start_times(tmp_path):
    make_small_file(tmp_path, "day")
    assert start_times(read_file("day", tmp_path)) == {
        4: datetime(2019, 5, 8, 13, 14, 12),
        7: datetime(2019, 5, 8, 13, 43, 6),
    }


def test_compare_two_blocks():
    averages = block_averages(np.array([[[10.0, 20.0]], [[12.0, 5.0]]]), [1, 2])
    times = {"day": {1: datetime(2019, 5, 8, 13, 0), 2: datetime(2019, 5, 8, 14, 30)}}
    row = compare("inside the day", "day", averages.loc[1], "day", averages.loc[2], times)
    # changes of 2 and 15 give 8.5 on average, and the average before is 15
    assert row["change_spikes_per_second"] == pytest.approx(8.5)
    assert row["change_percent"] == pytest.approx(100 * 8.5 / 15)
    assert (row["from_block"], row["to_block"], row["hours_apart"]) == (1, 2, 1.5)
    assert row["electrodes_halved_or_doubled"] == 1
