import numpy as np

from rows import copies_of, rows_of


def test_chosen_settings_give_ten_pieces_of_each_electrode():
    even = np.random.default_rng(0).normal(size=(3, 201, 4)).astype(np.float32)
    assert rows_of(even).shape == (3, 40)
    assert [copy.shape for copy in copies_of(even)] == [(3, 40)] * 8


def test_rows_end_one_second_after_the_go_sign():
    even = np.zeros((1, 201, 1), dtype=np.float32)
    even[0, 150:] = 7  # from 1.0 second on, when the next character is on the screen
    assert rows_of(even).any() == False
