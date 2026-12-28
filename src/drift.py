"""Measures how much the average signal of the electrodes changes."""
import numpy as np
import pandas as pd


def block_averages(signals, blocks):
    """average signal of each electrode (columns) in each block (rows)"""
    blocks = np.asarray(blocks)
    return pd.DataFrame({b: signals[blocks == b].mean(axis=(0, 1)) for b in np.unique(blocks)}).T


def change(before, after):
    """average size of the change of an electrode, and the same in percent of the average before"""
    size = np.abs(np.asarray(after) - np.asarray(before)).mean()
    return size, 100 * size / np.mean(before)


def change_by_chance(signals, blocks):
    """change between the odd and the even tries of the same block, averaged over the blocks

    Both halves were recorded at the same time, so nothing had time to drift. What is left is noise.
    """
    blocks = np.asarray(blocks)
    halves = []
    for b in np.unique(blocks):
        tries = signals[blocks == b]
        halves.append(change(tries[::2].mean(axis=(0, 1)), tries[1::2].mean(axis=(0, 1))))
    return tuple(np.mean(halves, axis=0))
