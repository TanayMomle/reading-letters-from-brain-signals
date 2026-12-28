import pytest

from load import read_file
from small_file import make_small_file
from timing import check_timing


def test_small_day(tmp_path):
    make_small_file(tmp_path, "day")
    # A try has 4 steps and starts 2 steps before the go sign. The next character comes 6-3, 12-9
    # and 27-23 steps after a go sign inside a block. The middle one is 3 steps, 0.03 seconds.
    assert check_timing(read_file("day", tmp_path), go_step=2) == pytest.approx({
        "tries_with_sitting_still": 5,
        "tries_equal_to_recording": 5,
        "step_on_the_clock_ms": 10,
        "seconds_before_go": 0.02,
        "seconds_from_go_on": 0.02,
        "seconds_from_go_to_next_character": 0.03,
    })


def test_a_wrong_go_step_is_noticed(tmp_path):
    make_small_file(tmp_path, "day")
    assert check_timing(read_file("day", tmp_path), go_step=1)["tries_equal_to_recording"] == 0
