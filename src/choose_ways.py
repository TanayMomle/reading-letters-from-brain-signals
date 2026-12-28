"""Compares settings for each way on the five choice days.

    python src/choose_ways.py

Writes results/way_settings.csv.
"""
import pandas as pd

from by_block import guess_by_block
from copies import changes, stretch
from days import CHOICE_DAYS
from load import load_day
from prepare import even_out, to_rows
from settings import END, PIECE, SMOOTH, START
from ways import average_letter, nearest_neighbours, regression

NEIGHBOURS = [1, 3, 5, 9, 15]
BRAKES = [0.01, 0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000]
# the change of the speed, and the change of the start in time steps
COPIES = [(0.1, 5), (0.1, 10), (0.2, 5), (0.2, 10)]
BRAKES_WITH_COPIES = [0.3, 3, 30]


def load_choice_days():
    days = []
    for day in CHOICE_DAYS:
        signals, characters, blocks = load_day(day)
        days.append((even_out(signals, blocks), characters, blocks))
    return days


if __name__ == "__main__":
    days = load_choice_days()
    table = []

    def rows_of(even):
        return to_rows(even, START, END, SMOOTH, PIECE)

    def try_out(way, setting, model, copies=None):
        right = tries = 0
        for number, (even, characters, blocks) in enumerate(days):
            guesses = guess_by_block(model, rows_of(even), characters, blocks, copies[number] if copies else ())
            right += (guesses == characters).sum()
            tries += len(characters)
        table.append({"way": way, "setting": setting, "right": right, "tries": tries,
                      "right_of_100": round(100 * right / tries, 1)})
        print(*table[-1].values())

    try_out("average letter", "no setting", average_letter())
    for count in NEIGHBOURS:
        try_out("nearest neighbours", f"{count} neighbours", nearest_neighbours(count))
    for brake in BRAKES:
        try_out("regression", f"brake {brake}", regression(brake))
    for speed, start in COPIES:
        copies = [[rows_of(stretch(even, *pair)) for pair in changes(speed, start)] for even, _, _ in days]
        for brake in BRAKES_WITH_COPIES:
            name = f"speed {speed:.0%}, start {10 * start} ms, brake {brake}"
            try_out("regression with copies", name, regression(brake), copies)
    pd.DataFrame(table).to_csv("results/way_settings.csv", index=False, lineterminator="\n")
