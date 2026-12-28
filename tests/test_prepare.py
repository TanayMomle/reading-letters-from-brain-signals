import numpy as np
import pytest

from prepare import even_out, to_rows


def test_even_out_takes_away_the_block_average_and_divides_by_the_spread():
    # 4 tries, 1 step, 1 electrode. Block 1 has 1 and 5 (average 3), block 2 has 10 and 14 (average 12).
    # That leaves -2, 2, -2, 2. Their spread is 2, so the result is -1, 1, -1, 1.
    signals = np.array([1, 5, 10, 14], dtype=np.uint8).reshape(4, 1, 1)
    assert even_out(signals, np.array([1, 1, 2, 2])).ravel() == pytest.approx([-1, 1, -1, 1])


def test_nearly_silent_electrode_stays_small():
    # one spike in 10,000 steps has a spread of 0.01. Divided by 0.01 the spike would be 100, with the
    # smallest spread of 0.1 it is about 10.
    signals = np.zeros((1, 10_000, 1), dtype=np.uint8)
    signals[0, 5] = 1
    assert even_out(signals, np.array([1])).max() == pytest.approx(10, abs=0.01)


def test_to_rows_cuts_the_window_and_averages_pieces():
    # the value of each step is its number counted from the go sign, and electrode 2 has it times 10
    steps = np.arange(-50, 151)
    even = np.stack([steps, steps * 10], axis=1)[None].astype(np.float32)
    # steps 0 1 | 2 3 have the averages 0.5 and 2.5
    assert to_rows(even, 0, 4, smooth=1, piece=2)[0] == pytest.approx([0.5, 5, 2.5, 25])


def test_smoothing_uses_nothing_from_outside_the_window():
    even = np.zeros((1, 201, 1), dtype=np.float32)
    even[0, 50 + 4] = 99  # the first step after a window that ends at step 4
    assert to_rows(even, 0, 4, smooth=3, piece=1)[0].tolist() == [0, 0, 0, 0]


def test_smoothing_is_a_moving_average():
    even = np.zeros((1, 201, 1), dtype=np.float32)
    even[0, 50 + 2] = 3  # with 3 steps the value 3 is spread as 1, 1, 1
    assert to_rows(even, 0, 5, smooth=3, piece=1)[0] == pytest.approx([0, 1, 1, 1, 0])
