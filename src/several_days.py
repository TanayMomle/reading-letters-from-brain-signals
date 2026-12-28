"""Trains one model on tries from several days."""
import numpy as np

from rows import copies_of, rows_of
from ways import regression


def examples(even, characters, weight=1):
    """the rows of the tries and of their stretched copies, with the names and the weight of each row"""
    rows = np.concatenate([rows_of(even), *copies_of(even)])
    return rows, np.resize(characters, len(rows)), np.full(len(rows), weight)


def learn(parts):
    """one model from several sets of examples. An example with weight 3 counts as much as three."""
    rows, characters, weights = (np.concatenate(part) for part in zip(*parts))
    return regression().fit(rows, characters, sample_weight=weights)
