"""Counts what is in one day of data.

    python src/counts.py

Writes results/practice_days.csv and results/tries_per_character.csv.
"""
import numpy as np
import pandas as pd

from days import PRACTICE_DAYS
from load import load_day

# Correlation says how much two electrodes go up and down together (1 is always, 0 is not at all).
# On 8 May and 18 December 2019, 99 of 100 pairs are below 0.1, so a pair above 0.5 is far from usual.
ALIKE = 0.5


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
        "electrode_pairs_almost_the_same": len(alike_pairs(signals)),
    }


def silent(signals):
    """true for each electrode whose value never changes in the whole day"""
    return (signals == signals[0, 0]).all(axis=(0, 1))


def alike_pairs(signals):
    """pairs of electrodes (counted from 1) whose spikes go up and down together"""
    steps = signals.reshape(-1, signals.shape[2])
    # an electrode that never changes has no correlation, and it is counted as silent already
    changing = np.flatnonzero(~silent(signals))
    correlation = np.corrcoef(steps[:, changing], rowvar=False)
    pairs = np.argwhere(np.triu(correlation, 1) > ALIKE)
    return [(int(changing[a]) + 1, int(changing[b]) + 1) for a, b in pairs]


if __name__ == "__main__":
    rows, tries = [], {}
    for day in PRACTICE_DAYS:
        signals, characters, blocks = load_day(day)
        rows.append({"day": day, **count_day(signals, characters, blocks)})
        tries[day] = pd.Series(characters).value_counts()
        print(day, "electrodes that are almost the same:", alike_pairs(signals))
    table = pd.DataFrame(rows)
    table.to_csv("results/practice_days.csv", index=False, lineterminator="\n")
    pd.DataFrame(tries).to_csv("results/tries_per_character.csv", index_label="character", lineterminator="\n")
    print(table.T.to_string(header=False))
