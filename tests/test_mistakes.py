from mistakes import common_mistakes, mixed_up


def test_mixed_up_and_common_mistakes():
    # a guessed as b twice, b guessed as a once, c guessed as b once
    characters = ["a", "a", "a", "b", "b", "c", "c"]
    guesses = ["a", "b", "b", "a", "b", "b", "c"]
    table = mixed_up(characters, guesses, order=["a", "b", "c", "d"])
    assert table.to_numpy().tolist() == [[1, 2, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]]
    pairs = common_mistakes(table)
    # a and b: 2 + 1 = 3 mistakes. b and c: 1 mistake, always c guessed as b.
    assert pairs.to_numpy().tolist() == [["a", "b", 3, 2, 1], ["b", "c", 1, 0, 1]]
