"""Compares the four ways on each of the five choice days.

    python src/compare_ways.py

Writes results/ways.csv.
"""
import pandas as pd

from by_block import guess_by_block
from days import CHOICE_DAYS
from rows import copies_of, load_even, rows_of
from score import score
from ways import average_letter, nearest_neighbours, regression

WAYS = {
    "average letter": average_letter,
    "nearest neighbours": nearest_neighbours,
    "regression": regression,
    "regression with copies": regression,
}

if __name__ == "__main__":
    table = []
    days = {day: load_even(day) for day in CHOICE_DAYS}
    for way, make_model in WAYS.items():
        all_right = all_tries = 0
        for day, (even, characters, blocks) in days.items():
            copies = copies_of(even) if way == "regression with copies" else ()
            right = (guess_by_block(make_model(), rows_of(even), characters, blocks, copies) == characters).sum()
            table.append({"way": way, "day": day, **score(right, len(characters))})
            all_right, all_tries = all_right + right, all_tries + len(characters)
        table.append({"way": way, "day": "all five days", **score(all_right, all_tries)})
    table = pd.DataFrame(table)
    table.to_csv("results/ways.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
