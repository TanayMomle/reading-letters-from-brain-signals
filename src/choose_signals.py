"""Compares settings for the signals with the simplest way, the average letter.

    python src/choose_signals.py

Writes results/signal_settings.csv. Uses only the five choice days.
"""
import itertools

import pandas as pd

from by_block import guess_by_block
from days import CHOICE_DAYS
from prepare import to_rows
from rows import load_even
from ways import average_letter

# all in time steps of 10 milliseconds
ENDS = [100, 120, 150]
SMOOTHINGS = [1, 5, 11, 21, 31]
PIECES = [5, 10]

if __name__ == "__main__":
    days = [load_even(day) for day in CHOICE_DAYS]
    table = []
    for end, smooth, piece in itertools.product(ENDS, SMOOTHINGS, PIECES):
        right = tries = 0
        for even, characters, blocks in days:
            rows = to_rows(even, 0, end, smooth, piece)
            right += (guess_by_block(average_letter(), rows, characters, blocks) == characters).sum()
            tries += len(characters)
        table.append({"window_ends_ms": end * 10, "smoothing_ms": smooth * 10, "piece_ms": piece * 10,
                      "right": right, "tries": tries, "right_of_100": round(100 * right / tries, 1)})
    table = pd.DataFrame(table)
    table.to_csv("results/signal_settings.csv", index=False, lineterminator="\n")
    print(table.pivot(index=["smoothing_ms", "piece_ms"], columns="window_ends_ms", values="right_of_100"))
