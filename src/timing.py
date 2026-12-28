"""Checks the letter tries against the long recording of the same day.

    python src/timing.py

Writes results/timing.csv.
"""
import numpy as np
import pandas as pd

from days import PRACTICE_DAYS
from load import GO_STEP, STEP_SECONDS, read_file


def check_timing(file, go_step=GO_STEP):
    recording = file["neuralActivityTimeSeries"]
    clock = file["clockTimeSeries"].ravel()
    # the file counts time steps from 1
    go = file["goPeriodOnsetTimeBin"].ravel() - 1
    shown = file["delayPeriodOnsetTimeBin"].ravel() - 1
    blocks = file["blockNumsTimeSeries"].ravel()
    characters = np.array([str(cue[0]) for cue in file["characterCues"].ravel()])

    equal = 0
    for character in np.unique(characters):
        for go_sign, one_try in zip(go[characters == character], file["neuralActivityCube_" + character]):
            start = go_sign - go_step
            equal += np.array_equal(recording[start : start + len(one_try)], one_try)

    same_block = blocks[go[1:]] == blocks[go[:-1]]
    return {
        "tries_with_sitting_still": len(go),
        "tries_equal_to_recording": equal,
        "step_on_the_clock_ms": round(1000 * np.median(np.diff(clock)), 3),
        "seconds_before_go": go_step * STEP_SECONDS,
        "seconds_from_go_on": round((len(one_try) - go_step) * STEP_SECONDS, 2),
        "seconds_from_go_to_next_character": round(np.median((shown[1:] - go[:-1])[same_block]) * STEP_SECONDS, 2),
    }


if __name__ == "__main__":
    table = pd.DataFrame([{"day": day, **check_timing(read_file(day))} for day in PRACTICE_DAYS])
    table.to_csv("results/timing.csv", index=False, lineterminator="\n")
    print(table.T.to_string(header=False))
