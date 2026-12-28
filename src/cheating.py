"""Four checks that the score comes from the signals of the writing.

    python src/cheating.py

Writes results/cheating.csv. Uses the five choice days, never 8 May.
"""
import numpy as np
import pandas as pd

from by_block import guess_by_block
from days import CHOICE_DAYS
from load import GO_STEP, read_file
from prepare import even_out, to_rows
from rows import copies_of, load_even, rows_of
from settings import PIECE, SMOOTH
from ways import regression

NEAR_COPIES = [184, 185, 186, 187]  # electrodes 185 to 188, counted from 0 here
ELECTRODES = [48, 96, 144]
# each chance step runs five times, so one lucky draw can't decide
REPEATS = 5


def mix_names(characters, blocks, chance):
    """the same names in a chance order, so that a name has nothing to do with its try any more"""
    mixed = characters.copy()
    for block in np.unique(blocks):
        mixed[blocks == block] = chance.permutation(characters[blocks == block])
    return mixed


def before_character(file, steps=GO_STEP):
    """the last half second before each character appears on the screen, cut from the long recording"""
    # the file counts time steps from 1
    shown = file["delayPeriodOnsetTimeBin"].ravel() - 1
    recording = file["neuralActivityTimeSeries"]
    return np.stack([recording[start - steps : start] for start in shown])


def only(electrodes, rows, electrode_count):
    """the columns of the given electrodes. A row holds all electrodes of piece 1, then of piece 2 and so on."""
    pieces = np.arange(0, rows.shape[1], electrode_count)
    return rows[:, (pieces[:, None] + np.sort(electrodes)).ravel()]


if __name__ == "__main__":
    chance = np.random.default_rng(0)
    scores = {}

    def note(check, value):
        scores.setdefault(check, []).append(100 * value)

    for day in CHOICE_DAYS:
        even, characters, blocks = load_even(day)
        rows, copies = rows_of(even), copies_of(even)
        all_electrodes = np.arange(even.shape[2])

        def right(electrodes=all_electrodes, names=characters):
            chosen = [only(electrodes, version, len(all_electrodes)) for version in (rows, *copies)]
            return (guess_by_block(regression(), chosen[0], names, blocks, chosen[1:]) == characters).mean()

        # Copies that start earlier would bring in signals from after the go sign, so there are none here.
        def without_copies(rows):
            return (guess_by_block(regression(), rows, characters, blocks) == characters).mean()

        note("everything as chosen", right())
        note("no copies, 1.0 second after the go sign", without_copies(rows))
        note("no copies, half second before the go sign", without_copies(to_rows(even, -GO_STEP, 0, SMOOTH, PIECE)))
        # to_rows counts from the go sign, and here the 50 steps end where the character appears
        earlier = even_out(before_character(read_file(day)), blocks)
        note("no copies, half second before the character appears", without_copies(to_rows(earlier, -GO_STEP, 0, SMOOTH, PIECE)))
        for _ in range(REPEATS):
            note("mixed names", right(names=mix_names(characters, blocks, chance)))
        note("without electrodes 185 to 188", right(np.delete(all_electrodes, NEAR_COPIES)))
        for count in ELECTRODES:
            for _ in range(REPEATS):
                note(f"{count} electrodes by chance", right(chance.choice(all_electrodes, count, replace=False)))

    table = []
    for check, values in scores.items():
        # every day has 310 tries, so the average over the days is the score of all tries together
        runs = np.array(values).reshape(len(CHOICE_DAYS), -1).mean(axis=0)
        table.append({"check": check, "runs": len(runs), "right_of_100": runs.mean(), "lowest": runs.min(), "highest": runs.max()})
    table = pd.DataFrame(table).round(1)
    table.to_csv("results/cheating.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
