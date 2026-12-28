"""Prepares the signals of one day for the models. No step needs the names of the characters."""
import numpy as np
from scipy.ndimage import uniform_filter1d

from load import GO_STEP

# An electrode with 1 spike per second has a spread of about 0.1. Smaller spreads are counted as 0.1,
# so that one spike of a nearly silent electrode doesn't turn into a huge number.
SMALLEST_SPREAD = 0.1


def even_out(signals, blocks):
    """takes away the average of each electrode in its block, then divides by its spread on that day"""
    even = signals.astype(np.float32)
    for block in np.unique(blocks):
        tries = blocks == block
        even[tries] -= even[tries].mean(axis=(0, 1), dtype=np.float64)
    return even / np.maximum(even.std(axis=(0, 1), dtype=np.float64), SMALLEST_SPREAD).astype(np.float32)


def to_rows(even, start, end, smooth, piece):
    """one row of numbers for each try: the average of each electrode in each short piece of time

    All four numbers are time steps of 10 milliseconds. The window goes from start to end, counted
    from the go sign. Smoothing is a moving average over the given number of steps.
    """
    # the window is cut first, so that smoothing brings in nothing from outside the window
    window = even[:, GO_STEP + start : GO_STEP + end]
    smoothed = uniform_filter1d(window, smooth, axis=1, mode="nearest")
    tries, steps, electrodes = smoothed.shape
    return smoothed.reshape(tries, steps // piece, piece, electrodes).mean(axis=2).reshape(tries, -1)
