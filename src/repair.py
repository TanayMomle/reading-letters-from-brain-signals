"""Repairs a model with the first rounds of a new day.

    python src/repair.py

Writes results/repair.csv. Uses only the four December days as new days. The test is always the second
block of the day, so all numbers can be compared.
"""
import numpy as np
import pandas as pd

from days import DECEMBER_DAYS, PRACTICE_DAYS
from rows import load_even, rows_of
from score import score
from several_days import examples, learn

ROUNDS = [1, 2, 3, 5]
WEIGHTS = [1, 3, 10]


def tries_of_rounds(characters, rounds):
    """how many tries it takes until every character came this many times"""
    return max(np.flatnonzero(characters == character)[rounds - 1] for character in np.unique(characters)) + 1


if __name__ == "__main__":
    right = {}
    for day in DECEMBER_DAYS:
        old = [examples(*load_even(earlier)[:2]) for earlier in PRACTICE_DAYS[: PRACTICE_DAYS.index(day)]]
        even, characters, blocks = load_even(day)
        test = blocks != blocks[0]
        rows, answers = rows_of(even)[test], characters[test]

        def note(model, way, rounds, weight):
            count = (model.predict(rows) == answers).sum()
            right.setdefault((way, rounds, weight), {})[day] = (count, len(answers))
            print(day, way, rounds, weight, count, flush=True)

        note(learn(old), "no repair", 0, 1)
        for rounds in ROUNDS:
            first = slice(tries_of_rounds(characters, rounds))
            note(learn([examples(even[first], characters[first])]), "only new examples", rounds, 1)
            for weight in WEIGHTS:
                note(learn([*old, examples(even[first], characters[first], weight)]), "repair", rounds, weight)

    table = []
    for (way, rounds, weight), days in right.items():
        days["all four days"] = tuple(np.sum(list(days.values()), axis=0))
        for day, (count, tries) in days.items():
            table.append({"way": way, "new_rounds": rounds, "weight": weight, "day": day, **score(count, tries)})
    table = pd.DataFrame(table)
    table.to_csv("results/repair.csv", index=False, lineterminator="\n")
    print(table[table["day"] == "all four days"].to_string(index=False))
