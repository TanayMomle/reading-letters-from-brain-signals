import pytest

from shortcut import (
    characters_per_block,
    full_rounds,
    right_if_only_block_known,
    right_if_only_place_known,
    right_if_round_is_remembered,
    same_as_previous,
)


def test_characters_per_block():
    table = characters_per_block(["a", "b", "a", "b"], [1, 1, 1, 2])
    assert table.loc["a"].tolist() == [2, 0]
    assert table.loc["b"].tolist() == [1, 1]


def test_only_block_known():
    # block 1 holds a and b equally, so 1 of 2 is right. Block 2 holds only c, so 2 of 2 are right.
    table = characters_per_block(["a", "b", "c", "c"], [1, 1, 2, 2])
    assert right_if_only_block_known(table) == pytest.approx(3 / 4)


def test_place_gives_everything_away_when_the_order_repeats():
    assert right_if_only_place_known(["a", "b", "c"] * 3, [1] * 3 + [2] * 3 + [3] * 3) == pytest.approx(1)


def test_place_gives_nothing_away_when_the_order_changes():
    assert right_if_only_place_known(["a", "b", "b", "a"], [1, 1, 2, 2]) == 0


def test_a_tie_between_two_characters_counts_half():
    # one place, blocks a, b, a. For the first a the others are b and a (half right), for b they
    # are a and a (wrong), for the last a they are a and b (half right). Together 1 of 3.
    assert right_if_only_place_known(["a", "b", "a"], [1, 2, 3]) == pytest.approx(1 / 3)


def test_same_as_previous_does_not_cross_blocks():
    # inside block 1: a-a same, a-b not. The step from b to b crosses into block 2 and is left out.
    assert same_as_previous(["a", "a", "b", "b"], [1, 1, 1, 2]) == pytest.approx(1 / 2)


def test_full_rounds():
    # two characters, so a round has 2 tries. ab and ba are full rounds, aa and bb are not.
    assert full_rounds(["a", "b", "b", "a"], [1, 1, 1, 1]) == 1
    assert full_rounds(["a", "b", "a", "a", "b", "b"], [1, 1, 1, 1, 2, 2]) == pytest.approx(1 / 3)


def test_remembering_the_round():
    # 3 characters: right in 1 of 3, then 1 of 2, then always. (1/3 + 1/2 + 1) / 3 = 11/18
    assert right_if_round_is_remembered(3) == pytest.approx(11 / 18)
