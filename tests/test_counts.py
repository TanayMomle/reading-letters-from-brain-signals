import numpy as np

from counts import count_day, silent


def small_day():
    # 5 tries, 2 time steps, 3 electrodes. Electrode 1 stays at 0 and electrode 2 stays at 7.
    signals = np.zeros((5, 2, 3))
    signals[:, :, 0] = np.arange(10).reshape(5, 2)
    signals[:, :, 2] = 7
    return signals


def test_counts_of_a_small_day():
    signals = small_day()
    signals[4, 1, 0] = np.nan
    assert count_day(signals, ["a", "b", "a", "a", "b"], [1, 1, 2, 2, 5]) == {
        "tries": 5,
        "characters": 2,
        "fewest_tries_of_a_character": 2,
        "most_tries_of_a_character": 3,
        "blocks": 3,
        "empty_values": 1,
        "silent_electrodes": 2,
    }


def test_an_electrode_that_changes_once_is_not_silent():
    signals = small_day()
    signals[3, 0, 1] = 1
    assert silent(signals).tolist() == [False, False, True]
