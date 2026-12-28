import pytest

from score import score


def test_range_for_chance():
    # Wilson by hand for 50 of 100 with z = 1.96, so z*z = 3.8416:
    # middle = (0.5 + 3.8416 / 200) / (1 + 0.038416) = 0.5
    # half   = 1.96 * sqrt(0.25 / 100 + 3.8416 / 40000) / 1.038416 = 0.0962
    result = score(50, 100)
    assert result == {"right": 50, "tries": 100, "right_of_100": 50.0,
                      "low": pytest.approx(40.4), "high": pytest.approx(59.6)}
