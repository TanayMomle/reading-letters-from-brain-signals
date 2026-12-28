"""Measures pass mark 1: 8 May 2019 with the chosen way.

    python src/mark1.py

Writes results/mark1.csv and results/guesses_8_may.csv.
"""
import pandas as pd

from by_block import guess_by_block
from rows import copies_of, load_even, rows_of
from score import score
from ways import regression

DAY = "t5.2019.05.08"
NEEDED = 90

if __name__ == "__main__":
    even, characters, blocks = load_even(DAY)
    guesses = guess_by_block(regression(), rows_of(even), characters, blocks, copies_of(even))
    right = int((guesses == characters).sum())
    # the exact count decides, because a rounded 89.96 would look like 90
    passed = 100 * right >= NEEDED * len(characters)
    result = {"mark": 1, "day": DAY, "needed": NEEDED, **score(right, len(characters)), "passed": passed}
    pd.DataFrame([result]).to_csv("results/mark1.csv", index=False, lineterminator="\n")
    table = pd.DataFrame({"block": blocks, "character": characters, "guess": guesses})
    table.to_csv("results/guesses_8_may.csv", index=False, lineterminator="\n")
    print(result)
    print("right of 100 in each block:", (table["character"] == table["guess"]).groupby(table["block"]).mean().mul(100).round(1).to_dict())
