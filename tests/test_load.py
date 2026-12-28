import pytest

from load import load_day
from small_file import make_small_file


def test_small_day_comes_back_in_recorded_order(tmp_path):
    make_small_file(tmp_path, "day")
    signals, characters, blocks = load_day("day", tmp_path)
    assert characters.tolist() == ["b", "a", "b", "a"]
    # the go signs at steps 3 and 15 are in block 4, those at 23 and 29 in block 7
    assert blocks.tolist() == [4, 4, 7, 7]
    assert signals.shape == (4, 4, 2)
    # step n of the recording holds 2n and 2n+1. The tries start at steps 0, 12, 20 and 26.
    assert signals[:, 0].tolist() == [[0, 1], [24, 25], [40, 41], [52, 53]]
    assert signals[0].tolist() == [[0, 1], [2, 3], [4, 5], [6, 7]]


def test_missing_day_says_what_to_do(tmp_path):
    with pytest.raises(SystemExit, match="DATA.md"):
        load_day("day", tmp_path)
