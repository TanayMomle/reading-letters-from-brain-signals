"""Tests a model inside one day: each block is guessed by a model that learned from the other blocks."""
import numpy as np


def guess_by_block(model, rows, characters, blocks, copies=()):
    """copies are more versions of rows. Only the copies of the training tries are used."""
    guesses = np.empty_like(characters)
    for block in np.unique(blocks):
        test = blocks == block
        training = np.concatenate([version[~test] for version in (rows, *copies)])
        names = np.tile(characters[~test], 1 + len(copies))
        guesses[test] = model.fit(training, names).predict(rows[test])
    return guesses
