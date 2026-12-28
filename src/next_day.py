"""Learns from all earlier days and tests every later day.

    python src/next_day.py

Writes results/next_day.csv.
"""
import numpy as np
import pandas as pd

from days import PRACTICE_DAYS, days_between
from rows import load_even, rows_of
from score import score
from several_days import examples, learn
from ways import average_letter

if __name__ == "__main__":
    # 6 January 2020 comes in after the rehearsal (see pass_marks.md)
    names = PRACTICE_DAYS[:-1]
    days = {day: load_even(day) for day in names}
    parts, table = [], []
    for number, last in enumerate(names[:-1], start=1):
        parts.append(examples(*days[last][:2]))
        model = learn(parts)
        earlier = [days[day] for day in names[:number]]
        simple = average_letter().fit(np.concatenate([rows_of(even) for even, _, _ in earlier]),
                                      np.concatenate([characters for _, characters, _ in earlier]))
        for test in names[number:]:
            even, characters, _ = days[test]
            rows = rows_of(even)
            table.append({
                "last_training_day": last, "training_days": number, "test_day": test,
                "days_between": days_between(last, test),
                **score((model.predict(rows) == characters).sum(), len(characters)),
                "average_letter": score((simple.predict(rows) == characters).sum(), len(characters))["right_of_100"],
            })
            print(*table[-1].values(), flush=True)
    pd.DataFrame(table).to_csv("results/next_day.csv", index=False, lineterminator="\n")
