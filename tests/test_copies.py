import numpy as np
import pytest

from copies import changes, stretch

# the value of each step is its number counted from the go sign, from -50 to 150
STEPS = np.arange(-50, 151, dtype=np.float32).reshape(1, 201, 1)


def at(copy, step):
    return copy[0, 50 + step, 0]


def test_twice_as_fast():
    # after 10 steps he is where he was after 20
    copy = stretch(STEPS, 2, 0)
    assert (at(copy, 0), at(copy, 10), at(copy, -10)) == (0, 20, -20)


def test_later_start():
    # 5 steps later: what came at step 7 comes at step 12 now
    assert at(stretch(STEPS, 1, 5), 12) == 7


def test_between_two_steps_it_takes_the_part_of_each():
    # at 1.1 times the speed, step 5 comes from 5.5, halfway between 5 and 6
    assert at(stretch(STEPS, 1.1, 0), 5) == pytest.approx(5.5)


def test_outside_the_try_the_last_step_stays():
    assert at(stretch(STEPS, 2, 0), 150) == 150


def test_eight_changes():
    pairs = changes(0.1, 5)
    assert len(pairs) == 8
    assert (1, 0) not in pairs
    assert (0.9, -5) in pairs and (1.1, 5) in pairs and (1, 5) in pairs
