import numpy as np

from repair import tries_of_rounds


def test_tries_of_full_rounds():
    # two rounds of a, b, c in mixed order: 3 tries for one round, 6 for two
    characters = np.array(["b", "a", "c", "a", "c", "b", "c"])
    assert [tries_of_rounds(characters, rounds) for rounds in (1, 2)] == [3, 6]


def test_a_character_that_comes_late_makes_the_rounds_longer():
    # b comes for the second time only at try 6
    characters = np.array(["a", "b", "a", "a", "a", "b", "a"])
    assert tries_of_rounds(characters, 2) == 6
