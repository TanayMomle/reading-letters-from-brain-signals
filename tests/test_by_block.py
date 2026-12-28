import numpy as np
from sklearn.neighbors import NearestCentroid

from by_block import guess_by_block


class Recorder:
    """keeps what it learned from, and always guesses the first character it saw"""

    def __init__(self):
        self.seen = []

    def fit(self, rows, characters):
        self.seen.append((rows.ravel().tolist(), characters.tolist()))
        return self

    def predict(self, rows):
        return np.repeat(self.seen[-1][1][0], len(rows))


def test_a_block_is_never_guessed_by_a_model_that_saw_it():
    model = Recorder()
    rows = np.array([[1], [2], [3], [4]])
    guesses = guess_by_block(model, rows, np.array(["a", "b", "c", "d"]), np.array([5, 5, 7, 9]))
    assert model.seen == [([3, 4], ["c", "d"]), ([1, 2, 4], ["a", "b", "d"]), ([1, 2, 3], ["a", "b", "c"])]
    assert guesses.tolist() == ["c", "c", "a", "a"]


def test_average_letter_takes_the_nearest_average():
    # in block 1 the average of a is 1 and the average of b is 10. In block 2 the value 4 is nearer to
    # a (distance 3) than to b (distance 6), and 6 is nearer to b (4) than to a (5).
    rows = np.array([[0.0], [2.0], [9.0], [11.0], [4.0], [6.0], [3.0], [8.0]])
    characters = np.array(["a", "a", "b", "b", "a", "b", "a", "b"])
    guesses = guess_by_block(NearestCentroid(), rows, characters, np.array([1, 1, 1, 1, 2, 2, 2, 2]))
    assert guesses[4:].tolist() == ["a", "b", "a", "b"]


def test_only_training_tries_get_copies():
    model = Recorder()
    rows = np.array([[1], [2], [3]])
    guess_by_block(model, rows, np.array(["a", "b", "c"]), np.array([5, 7, 7]), copies=[rows * 10])
    assert model.seen == [([2, 3, 20, 30], ["b", "c", "b", "c"]), ([1, 10], ["a", "a"])]
