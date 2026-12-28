"""Counts what is in one day of data."""
import numpy as np
import pandas as pd


def count_day(signals, characters, blocks):
    tries = pd.Series(characters).value_counts()
    return {
        "tries": len(characters),
        "characters": len(tries),
        "fewest_tries_of_a_character": int(tries.min()),
        "most_tries_of_a_character": int(tries.max()),
        "blocks": len(np.unique(blocks)),
        "empty_values": int(np.isnan(signals).sum()),
        "silent_electrodes": int(silent(signals).sum()),
    }


def silent(signals):
    """true for each electrode whose value never changes in the whole day"""
    return (signals == signals[0, 0]).all(axis=(0, 1))
