import numpy as np

from cheating import before_character, mix_names, only
from load import read_file
from small_file import make_small_file


def test_mixed_names_stay_in_their_block():
    characters = np.array(["a", "b", "c", "d", "e", "f", "g", "h"])
    blocks = np.array([1, 1, 1, 1, 2, 2, 2, 2])
    mixed = mix_names(characters, blocks, np.random.default_rng(0))
    assert sorted(mixed[:4]) == ["a", "b", "c", "d"] and sorted(mixed[4:]) == ["e", "f", "g", "h"]
    assert mixed.tolist() != characters.tolist()


def test_steps_before_the_character(tmp_path):
    make_small_file(tmp_path, "day")
    file = read_file("day", tmp_path)
    # the second character appears at step 6 when counting from 1, so the 2 steps before are 4 and 5,
    # index 3 and 4. Index n of the recording holds 2n and 2n+1.
    file["delayPeriodOnsetTimeBin"] = file["delayPeriodOnsetTimeBin"][1:]
    assert before_character(file, steps=2)[0].tolist() == [[6, 7], [8, 9]]


def test_only_some_electrodes():
    # 1 try, 2 pieces, 3 electrodes: piece 1 holds 10 11 12, piece 2 holds 20 21 22
    rows = np.array([[10, 11, 12, 20, 21, 22]])
    assert only(np.array([2, 0]), rows, 3).tolist() == [[10, 12, 20, 22]]
