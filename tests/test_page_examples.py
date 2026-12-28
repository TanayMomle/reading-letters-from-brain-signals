import numpy as np
import pandas as pd

from page_examples import by_busiest_time, first_tries, likeliest


def test_first_tries():
    assert first_tries(np.array(["b", "a", "b", "c", "a"])) == {"a": 1, "b": 0, "c": 3}


def test_electrodes_are_sorted_by_their_busiest_time():
    # 2 tries, 2 pieces of time, 3 electrodes. Averages: 1 then 4, 5 then 0, 7 then 2.
    pieces = np.array([[[1, 5, 6], [4, 0, 2]], [[1, 5, 8], [4, 0, 2]]])
    # the electrodes 1 and 2 are busiest in the first piece, and electrode 2 is the stronger one
    assert by_busiest_time(pieces).tolist() == [2, 1, 0]


def test_likeliest():
    assert likeliest(np.array(["a", "b", "c"]), np.array([20.0, 70.004, 9.996]), count=2) == [("b", 70.0), ("a", 20.0)]


def test_the_saved_tries_are_the_ones_of_the_fair_test():
    top = pd.read_csv("results/page/top_five.csv").query("rank == 1").set_index(["day", "try"])
    guesses = pd.read_csv("results/fair_test/guesses.csv").set_index(["day", "try"]).loc[top.index]
    assert len(top) == 31
    assert top[["character", "guess"]].equals(guesses[["character", "guess"]])
    assert np.allclose(top["percent"], guesses["percent_sure"], atol=0.011)
