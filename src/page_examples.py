"""Saves one real try of each character for the web page.

    python src/page_examples.py

Takes the first try of each character on 8 January 2020, a closed day, and the model of mark 2. Run it after
src/fair_test.py. Writes results/page/signals.csv and results/page/top_five.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from confidence import to_percent
from days import CLOSED_DAYS, PRACTICE_DAYS
from fair_test import load_new_days
from rows import load_even, rows_of
from settings import SURENESS
from several_days import examples, learn

DAY = CLOSED_DAYS[0]
FOLDER = Path("results/page")


def first_tries(characters):
    """the place of the first try of each character. The same rule for all, so no try is picked for its result."""
    names, places = np.unique(characters, return_index=True)
    return dict(zip(names.tolist(), places.tolist()))


def by_busiest_time(pieces):
    """the electrodes, sorted by the piece of time in which their average over all tries is highest

    pieces: tries x pieces of time x electrodes. In the same piece the one with the higher average comes first.
    """
    average = pieces.mean(axis=0)
    return np.lexsort((-average.max(axis=0), average.argmax(axis=0)))


def likeliest(names, percent, count=5):
    """the names with the highest percent, highest first"""
    order = np.argsort(-percent, kind="stable")[:count]
    return [(str(names[place]), round(float(percent[place]), 2)) for place in order]


if __name__ == "__main__":
    model = learn([examples(*load_even(day)[:2]) for day in PRACTICE_DAYS])
    even, characters, _ = load_new_days([DAY], "data")[DAY]
    rows = rows_of(even)
    percent = 100 * to_percent(model.decision_function(rows), SURENESS)
    pieces = rows.reshape(len(rows), -1, even.shape[2])
    order = by_busiest_time(pieces)

    signals, top = [], []
    for character, place in first_tries(characters).items():
        table = pd.DataFrame(pieces[place][:, order].round(2), columns=[f"electrode_{number + 1}" for number in order])
        table.insert(0, "character", character)
        table.insert(1, "piece", np.arange(1, len(table) + 1))
        signals.append(table)
        for rank, (guess, sure) in enumerate(likeliest(model.classes_, percent[place]), start=1):
            top.append({"day": DAY, "try": place + 1, "character": character, "rank": rank, "guess": guess, "percent": sure})
    FOLDER.mkdir(exist_ok=True)
    pd.concat(signals).to_csv(FOLDER / "signals.csv", index=False, lineterminator="\n")
    pd.DataFrame(top).to_csv(FOLDER / "top_five.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(top).query("rank == 1").to_string(index=False))
