"""Compares settings for the signals with the simplest way, the average letter.

    python src/choose_signals.py

Writes results/signal_settings.csv. Uses only the five choice days.
"""
import itertools

import pandas as pd
from sklearn.neighbors import NearestCentroid

from by_block import guess_by_block
from days import CHOICE_DAYS
from load import load_day
from prepare import even_out, to_rows

# all in time steps of 10 milliseconds
ENDS = [100, 120, 150]
SMOOTHINGS = [1, 5, 11, 21, 31]
PIECES = [5, 10]

if __name__ == "__main__":
    days = []
    for day in CHOICE_DAYS:
        signals, characters, blocks = load_day(day)
        days.append((even_out(signals, blocks), characters, blocks))
    table = []
    for end, smooth, piece in itertools.product(ENDS, SMOOTHINGS, PIECES):
        right = tries = 0
        for even, characters, blocks in days:
            rows = to_rows(even, 0, end, smooth, piece)
            right += (guess_by_block(NearestCentroid(), rows, characters, blocks) == characters).sum()
            tries += len(characters)
        table.append({"window_ends_ms": end * 10, "smoothing_ms": smooth * 10, "piece_ms": piece * 10,
                      "right": right, "tries": tries, "right_of_100": round(100 * right / tries, 1)})
    table = pd.DataFrame(table)
    table.to_csv("results/signal_settings.csv", index=False, lineterminator="\n")
    print(table.pivot(index=["smoothing_ms", "piece_ms"], columns="window_ends_ms", values="right_of_100"))
