"""Measures how much the average signal of the electrodes changes.

    python src/drift.py

Writes results/drift.csv.
"""
from datetime import datetime

import numpy as np
import pandas as pd

from days import PRACTICE_DAYS
from load import STEP_SECONDS, load_day, read_file


def block_averages(signals, blocks):
    """average signal of each electrode (columns) in each block (rows)"""
    blocks = np.asarray(blocks)
    return pd.DataFrame({b: signals[blocks == b].mean(axis=(0, 1)) for b in np.unique(blocks)}).T


def change(before, after):
    """average size of the change of an electrode, and the same in percent of the average before"""
    size = np.abs(np.asarray(after) - np.asarray(before)).mean()
    return size, 100 * size / np.mean(before)


def halved_or_doubled(before, after):
    """number of electrodes whose average went to half or less, or to double or more"""
    before, after = np.asarray(before), np.asarray(after)
    return int(((after <= before / 2) | (after >= before * 2)).sum())


def start_times(file):
    """start time of each block"""
    times = [datetime.strptime(str(t[0]), "%d-%b-%Y %H:%M:%S") for t in file["blockStartDates"].ravel()]
    return dict(zip(file["blockList"].ravel().tolist(), times))


def change_by_chance(signals, blocks):
    """change between the odd and the even tries of the same block, averaged over the blocks

    Both halves were recorded at the same time, so nothing had time to drift. What is left is noise.
    """
    blocks = np.asarray(blocks)
    halves = []
    for b in np.unique(blocks):
        tries = signals[blocks == b]
        halves.append(change(tries[::2].mean(axis=(0, 1)), tries[1::2].mean(axis=(0, 1))))
    return tuple(np.mean(halves, axis=0))


def compare(kind, day, before, to_day, after, times):
    size, percent = change(before, after)
    return {
        "kind": kind,
        "from_day": day,
        "from_block": before.name,
        "to_day": to_day,
        "to_block": after.name,
        "hours_apart": round((times[to_day][after.name] - times[day][before.name]).total_seconds() / 3600, 1),
        "change_spikes_per_second": size,
        "change_percent": percent,
        "electrodes_halved_or_doubled": halved_or_doubled(before, after),
    }


if __name__ == "__main__":
    averages, times, rows, chance = {}, {}, [], []
    for day in PRACTICE_DAYS:
        signals, _, blocks = load_day(day)
        averages[day] = block_averages(signals, blocks) / STEP_SECONDS
        times[day] = start_times(read_file(day))
        size, percent = change_by_chance(signals, blocks)
        chance.append({"kind": "noise", "from_day": day, "to_day": day,
                       "change_spikes_per_second": size / STEP_SECONDS, "change_percent": percent})
    for day in PRACTICE_DAYS:
        rows.append(compare("inside the day", day, averages[day].iloc[0], day, averages[day].iloc[-1], times))
    for day, following in zip(PRACTICE_DAYS, PRACTICE_DAYS[1:]):
        rows.append(compare("next day", day, averages[day].iloc[-1], following, averages[following].iloc[0], times))
    table = pd.DataFrame(rows + chance)
    whole = ["from_block", "to_block", "electrodes_halved_or_doubled"]
    table[whole] = table[whole].astype("Int64")
    table.to_csv("results/drift.csv", index=False, float_format="%.2f", lineterminator="\n")
    print(table.to_string(index=False, float_format="%.2f"))
    for day in PRACTICE_DAYS:
        print(day, "average spikes per second of an electrode in each block:", averages[day].mean(axis=1).round(1).to_dict())
