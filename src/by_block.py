"""Tests a model inside one day: each block is guessed by a model that learned from the other blocks."""
import numpy as np


def guess_by_block(model, rows, characters, blocks):
    guesses = np.empty_like(characters)
    for block in np.unique(blocks):
        test = blocks == block
        guesses[test] = model.fit(rows[~test], characters[~test]).predict(rows[test])
    return guesses
