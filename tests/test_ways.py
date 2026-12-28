import numpy as np

from ways import nearest_neighbours


def test_nearer_neighbours_count_more():
    # the 3 nearest to 0 are b at distance 1 and a at distances 4 and 5. Two votes of 1/4 and 1/5 are
    # 0.45 together, and one vote of 1/1 is 1. So b wins against two a.
    rows = np.array([[1.0], [4.0], [-5.0], [90.0]])
    model = nearest_neighbours(3).fit(rows, np.array(["b", "a", "a", "c"]))
    assert model.predict([[0.0]]).tolist() == ["b"]
