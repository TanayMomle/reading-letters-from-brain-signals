"""A look at the closed days after the fair test. It changes no result and chooses nothing.

    python src/look_back.py

Reads results/fair_test/guesses.csv. Writes four tables to results/look_back.
"""
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from confidence import groups
from days import CLOSED_DAYS, DECEMBER_DAYS, PRACTICE_DAYS
from drift import block_averages
from load import STEP_SECONDS, load_day
from mistakes import common_mistakes, mixed_up
from prepare import even_out
from rows import rows_of
from several_days import examples, learn

WAYS = ["guess", "guess_with_earlier_new_days", "guess_repaired", "guess_only_new"]
FOLDER = Path("results/look_back")


def letter_patterns(rows, characters):
    """the average row of each character, minus the average of all characters"""
    table = pd.DataFrame(rows).groupby(characters).mean()
    return table - table.mean()


def alike(one, other):
    """for each character how alike two sets of patterns are, from -1 to 1 (correlation)"""
    return one.T.corrwith(other.T)


def faded(before, after):
    """the electrodes that lost at least three quarters of their spikes"""
    return np.flatnonzero(np.asarray(after) <= np.asarray(before) / 4)


def switch_off(rows, electrodes, electrode_count):
    """sets the electrodes to 0, which means as usual"""
    rows = rows.reshape(len(rows), -1, electrode_count).copy()
    rows[:, :, electrodes] = 0
    return rows.reshape(len(rows), -1)


def load_all_days():
    with tempfile.TemporaryDirectory() as opened, zipfile.ZipFile("data/closed-days.zip") as files:
        files.extractall(opened)
        closed = {day: load_day(day, opened) for day in CLOSED_DAYS}
    return {day: load_day(day) for day in PRACTICE_DAYS} | closed


def right_by(guesses, columns):
    """how many tries each way has right, for each value of the columns

    The first 3 rounds of a day have no repaired guess, so the last two ways have fewer tries.
    """
    right = pd.DataFrame({way: guesses[way] == guesses["character"] for way in WAYS})
    right.insert(0, "tries", 1)
    right.insert(3, "later_tries", guesses["guess_repaired"].notna())
    right.insert(4, "guess_in_later_tries", right["guess"] & right["later_tries"])
    return right.astype(int).groupby([guesses[column] for column in columns]).sum()


if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    guesses = pd.read_csv("results/fair_test/guesses.csv")
    days = load_all_days()
    rows = {day: rows_of(even_out(signals, blocks)) for day, (signals, _, blocks) in days.items()}

    pairs = common_mistakes(mixed_up(guesses["character"], guesses["guess"]))
    may = pd.read_csv("results/common_mistakes.csv").set_index(["one", "other"])["mistakes"].rename("mistakes_8_may")
    pairs = pairs.join(may, on=["one", "other"]).fillna({"mistakes_8_may": 0}).astype({"mistakes_8_may": int})

    patterns = {day: letter_patterns(rows[day], days[day][1]) for day in days}
    december = sum(patterns[day] for day in DECEMBER_DAYS) / len(DECEMBER_DAYS)
    characters = right_by(guesses, ["character"])
    for day in [PRACTICE_DAYS[-1]] + CLOSED_DAYS:
        characters[f"like_december_{day[3:]}"] = alike(december, patterns[day]).round(2)
    characters = characters.sort_values("guess", kind="stable")

    model = learn([examples(even_out(days[day][0], days[day][2]), days[day][1]) for day in PRACTICE_DAYS])
    blocks_table = right_by(guesses, ["day", "block"])
    for day in CLOSED_DAYS:
        signals, names, blocks = days[day]
        spikes = block_averages(signals, blocks) / STEP_SECONDS
        lost = faded(spikes.iloc[0], spikes.iloc[-1])
        for block in spikes.index:
            here = blocks == block
            off = switch_off(rows[day][here], lost, signals.shape[2])
            blocks_table.loc[(day, block), ["spikes_per_second", "electrodes_that_fade", "guess_without_them"]] = [
                round(spikes.loc[block].mean(), 1), len(lost), (model.predict(off) == names[here]).sum()]

    blocks_table = blocks_table.convert_dtypes()
    sure = groups(guesses["percent_sure"].to_numpy() / 100, (guesses["guess"] == guesses["character"]).to_numpy())

    for name, table, index in (("mistakes", pairs, False), ("characters", characters, True),
                               ("blocks", blocks_table, True), ("confidence", pd.DataFrame(sure), False)):
        table.to_csv(FOLDER / f"{name}.csv", index=index, lineterminator="\n")
        print(table.head(12).to_string(index=index), "\n")
