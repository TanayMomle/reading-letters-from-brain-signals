"""The fair test: measures the pass marks 2, 3 and 4 on new days.

    python src/fair_test.py results/fair_test t5.2020.01.08 t5.2020.01.13 t5.2020.01.15

The first word is the output folder, the others are the new days. The model learns from all practice days
before the first new day. The program stops if the output folder exists, so that a test runs only one
time. Closed days are read from the locked zip after its fingerprint was checked.
"""
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from confidence import to_percent
from days import CLOSED_DAYS, PRACTICE_DAYS
from repair import tries_of_rounds
from rows import load_even, rows_of
from score import score
from settings import NEW_WEIGHT, SURENESS
from several_days import examples, learn
from unpack import fingerprint

ZIP_SHA256 = "3aa8fe4989a0a6b2bbc1ec5d267f50d0d52773fd3e9f44095a400b990bf66586"  # from pass_marks.md
NEW_ROUNDS = 3


def load_new_days(days, folder):
    if not set(days) & set(CLOSED_DAYS):
        return {day: load_even(day, folder) for day in days}
    locked = Path(folder) / "closed-days.zip"
    if not locked.exists():
        sys.exit(f"{locked} is missing. DATA.md says how to download and unpack the data.")
    if fingerprint(locked, "sha256") != ZIP_SHA256:
        sys.exit(f"The fingerprint of {locked} is not the one in pass_marks.md. Nothing was opened.")
    with tempfile.TemporaryDirectory() as opened, zipfile.ZipFile(locked) as files:
        files.extractall(opened)
        return {day: load_even(day, opened if day in CLOSED_DAYS else folder) for day in days}


def guess_day(even, characters, blocks, old, same_model, growing_model):
    """all guesses for one new day. The tries of the first rounds have no guess of the two models that learn from them."""
    rows = rows_of(even)
    percent = 100 * to_percent(same_model.decision_function(rows), SURENESS)
    count = tries_of_rounds(characters, NEW_ROUNDS)
    new = even[:count], characters[:count]
    later = np.arange(len(characters)) >= count
    repaired = learn([*old, examples(*new, NEW_WEIGHT)]).predict(rows)
    only_new = learn([examples(*new)]).predict(rows)
    return pd.DataFrame({
        "try": np.arange(1, len(characters) + 1), "block": blocks, "character": characters,
        "guess": same_model.classes_[percent.argmax(axis=1)],
        # rounded before it is used, so that everyone can count again from the file
        "percent_sure": percent.max(axis=1).round(2),
        "guess_with_earlier_new_days": growing_model.predict(rows),
        "guess_repaired": np.where(later, repaired, None), "guess_only_new": np.where(later, only_new, None),
    })


def measure(guesses):
    """one row for each mark and for the two numbers next to them"""
    def right(column, tries=slice(None)):
        return (guesses[column] == guesses["character"])[tries]

    later = guesses["guess_repaired"].notna()
    sure = guesses["percent_sure"] >= 90
    parts = [("mark 2, one model for all new days", 70, right("guess")),
             ("also learned from the new days before", None, right("guess_with_earlier_new_days")),
             ("mark 3, repaired with 3 rounds", 85, right("guess_repaired", later)),
             ("opponent, learned only from the 3 rounds", None, right("guess_only_new", later)),
             ("mark 4, at least 90 percent sure", 90, right("guess", sure))]
    table = []
    for name, needed, hits in parts:
        # a mark without a single try is missed
        numbers = score(hits.sum(), len(hits)) if len(hits) else {"right": 0, "tries": 0}
        passed = None if needed is None else bool(len(hits) and 100 * hits.sum() >= needed * len(hits))
        table.append({"what": name, "needed": needed, **numbers, "passed": passed})
    # mark 3 also has to beat its opponent
    table[2]["passed"] = table[2]["passed"] and table[2]["right"] > table[3]["right"]
    return pd.DataFrame(table).astype({"needed": "Int64"})


def run(output, days, folder="data"):
    output, days = Path(output), sorted(days)
    if output.exists():
        sys.exit(f"{output} already exists. A test runs only one time, so nothing was done.")
    unknown = set(days) - set(PRACTICE_DAYS + CLOSED_DAYS)
    if unknown:
        sys.exit(f"{', '.join(sorted(unknown))} is not in src/days.py. A day looks like t5.2020.01.06.")
    earlier = [day for day in PRACTICE_DAYS if day < days[0]]
    if not earlier:
        sys.exit(f"There is no practice day before {days[0]} to learn from.")
    new_days = load_new_days(days, folder)
    for day, (_, characters, _) in new_days.items():
        names, counts = np.unique(characters, return_counts=True)
        if counts.min() < NEW_ROUNDS:
            sys.exit(f"{day} has fewer than {NEW_ROUNDS} tries of {names[counts.argmin()]}. Mark 3 needs {NEW_ROUNDS}.")
    old = [examples(*load_even(day, folder)[:2]) for day in earlier]
    same_model = growing_model = learn(old)
    known, guesses = list(old), []
    for day in days:
        if guesses:
            growing_model = learn(known)
        even, characters, blocks = new_days[day]
        guesses.append(guess_day(even, characters, blocks, old, same_model, growing_model).assign(day=day))
        known.append(examples(even, characters))
    guesses = pd.concat(guesses, ignore_index=True)
    marks = measure(guesses)
    each_day = pd.concat([measure(part).assign(day=day) for day, part in guesses.groupby("day")])
    output.mkdir(parents=True)
    marks.to_csv(output / "marks.csv", index=False, lineterminator="\n")
    # a mark counts all new days together, so a single day has no passed or failed
    each_day.drop(columns=["needed", "passed"]).to_csv(output / "days.csv", index=False, lineterminator="\n")
    guesses.to_csv(output / "guesses.csv", index=False, lineterminator="\n")
    return marks


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Give the output folder and at least one day, for example: "
                 "python src/fair_test.py results/rehearsal t5.2020.01.06")
    print(run(sys.argv[1], sys.argv[2:]).to_string(index=False))
