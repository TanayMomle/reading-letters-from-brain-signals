import numpy as np

from counts import alike_pairs, count_day, silent


def small_day():
    # 5 tries, 2 time steps, 3 electrodes. Electrode 1 stays at 0 and electrode 2 stays at 7.
    signals = np.zeros((5, 2, 3))
    signals[:, :, 0] = np.arange(10).reshape(5, 2)
    signals[:, :, 2] = 7
    return signals


def test_counts_of_a_small_day():
    signals = small_day()
    signals[4, 1, 0] = np.nan
    signals[2, 0] = 0
    assert count_day(signals, ["a", "b", "a", "a", "b"], [1, 1, 2, 2, 5]) == {
        "tries": 5,
        "characters": 2,
        "fewest_tries_of_a_character": 2,
        "most_tries_of_a_character": 3,
        "blocks": 3,
        "empty_values": 1,
        "steps_with_only_zeros": 1,
        "silent_electrodes": 1,
        "electrodes_with_a_silent_try": 1,
        # electrode 1 never changes and electrode 0 has an empty value, so no pair can be compared
        "electrode_pairs_almost_the_same": 0,
    }


def test_a_silent_try_needs_zeros_in_every_step():
    signals = np.ones((2, 2, 2))
    signals[0, 0, 0] = 0  # electrode 0 is quiet for one step only
    signals[1, :, 1] = 0  # electrode 1 is quiet for a whole try
    assert count_day(signals, ["a", "b"], [1, 1])["electrodes_with_a_silent_try"] == 1


def test_an_electrode_that_changes_once_is_not_silent():
    signals = small_day()
    signals[3, 0, 1] = 1
    assert silent(signals).tolist() == [False, False, True]


def test_alike_pairs():
    # electrode 2 is always twice electrode 1, electrode 3 goes the other way, electrode 4 never changes
    steps = np.array([[1, 2, 3, 5], [2, 4, 2, 5], [3, 6, 1, 5]])
    assert alike_pairs(steps.reshape(1, 3, 4)) == [(1, 2)]
