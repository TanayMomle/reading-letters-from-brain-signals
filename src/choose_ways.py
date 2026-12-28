"""Compares settings for each way on the five choice days.

    python src/choose_ways.py

Writes results/way_settings.csv.
"""
import pandas as pd

from by_block import guess_by_block
from days import CHOICE_DAYS
from load import load_day
from prepare import even_out, to_rows
from settings import END, PIECE, SMOOTH, START
from ways import average_letter, nearest_neighbours, regression

NEIGHBOURS = [1, 3, 5, 9, 15]
BRAKES = [0.01, 0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000]


def load_choice_days():
    days = []
    for day in CHOICE_DAYS:
        signals, characters, blocks = load_day(day)
        days.append((even_out(signals, blocks), characters, blocks))
    return days


if __name__ == "__main__":
    days = load_choice_days()
    table = []

    def try_out(way, setting, model):
        right = tries = 0
        for even, characters, blocks in days:
            guesses = guess_by_block(model, to_rows(even, START, END, SMOOTH, PIECE), characters, blocks)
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
    pd.DataFrame(table).to_csv("results/way_settings.csv", index=False, lineterminator="\n")
