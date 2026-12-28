"""Counts what is in one day of data.

    python src/counts.py

Writes results/practice_days.csv and results/tries_per_character.csv.
"""
import numpy as np
import pandas as pd

from days import PRACTICE_DAYS
from load import load_day


def count_day(signals, characters, blocks):
    tries = pd.Series(characters).value_counts()
    return {
        "tries": len(characters),
        "characters": len(tries),
        "fewest_tries_of_a_character": int(tries.min()),
        "most_tries_of_a_character": int(tries.max()),
        "blocks": len(np.unique(blocks)),
        "empty_values": int(np.isnan(signals).sum()),
        # whole numbers can't hold an empty value, so a lost piece would show up as zeros
        "steps_with_only_zeros": int((signals == 0).all(axis=2).sum()),
        "silent_electrodes": int(silent(signals).sum()),
        "electrodes_with_a_silent_try": int((signals == 0).all(axis=1).any(axis=0).sum()),
    }


def silent(signals):
    """true for each electrode whose value never changes in the whole day"""
    return (signals == signals[0, 0]).all(axis=(0, 1))


if __name__ == "__main__":
    rows, tries = [], {}
    for day in PRACTICE_DAYS:
        signals, characters, blocks = load_day(day)
        rows.append({"day": day, **count_day(signals, characters, blocks)})
        tries[day] = pd.Series(characters).value_counts()
    table = pd.DataFrame(rows)
    table.to_csv("results/practice_days.csv", index=False, lineterminator="\n")
    pd.DataFrame(tries).to_csv("results/tries_per_character.csv", index_label="character", lineterminator="\n")
    print(table.T.to_string(header=False))
