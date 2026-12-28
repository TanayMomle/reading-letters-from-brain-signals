"""Compares how sure the model is with how often it is right.

    python src/confidence.py

Writes results/confidence.csv and results/confidence_groups.csv. Uses the four December days, each guessed
by a model that learned from all earlier days.
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from days import DECEMBER_DAYS, PRACTICE_DAYS
from rows import load_even, rows_of
from several_days import examples, learn

# groups by how sure the model is, in percent. Below 50 there is one group, because few tries are there.
EDGES = [0, 50, 60, 70, 80, 90, 100]


def to_percent(points, factor=1):
    """turns the points of the characters into probabilities that add up to 1 for each try"""
    points = points * factor
    # e to a large number is too big for the computer, so the highest points become 0 first
    grown = np.exp(points - points.max(axis=1, keepdims=True))
    return grown / grown.sum(axis=1, keepdims=True)


def penalty(points, right_place, factor=1):
    """the average of minus the logarithm of the probability that the right character got"""
    probability = to_percent(points, factor)[np.arange(len(points)), right_place]
    # a probability that is rounded to 0 has no logarithm
    return -np.log(np.maximum(probability, 1e-300)).mean()


def best_factor(points, right_place):
    # from 10 times less sure to 10 times more sure is far wider than needed
    return minimize_scalar(lambda factor: penalty(points, right_place, factor), bounds=(0.1, 10), method="bounded").x


def groups(sure, right):
    """how many tries are in each group, how sure the model was on average, and how many are right of 100"""
    # a try with exactly 100 percent belongs to the last group
    place = np.minimum(np.digitize(100 * sure, EDGES) - 1, len(EDGES) - 2)
    table = []
    for number in range(len(EDGES) - 1):
        chosen = place == number
        table.append({
            "sure_from": EDGES[number], "sure_to": EDGES[number + 1], "tries": int(chosen.sum()),
            "average_sure": round(100 * sure[chosen].mean(), 1) if chosen.any() else None,
            "right_of_100": round(100 * right[chosen].mean(), 1) if chosen.any() else None,
        })
    return table


if __name__ == "__main__":
    points, right_place, day_of_try = [], [], []
    for day in DECEMBER_DAYS:
        model = learn([examples(*load_even(earlier)[:2]) for earlier in PRACTICE_DAYS[: PRACTICE_DAYS.index(day)]])
        even, characters, _ = load_even(day)
        points.append(model.decision_function(rows_of(even)))
        right_place.append(np.searchsorted(model.classes_, characters))
        day_of_try += [day] * len(characters)
    points, right_place, day_of_try = np.concatenate(points), np.concatenate(right_place), np.array(day_of_try)
    right = points.argmax(axis=1) == right_place

    # for each day a factor from the other three days, to see if it also helps on a day it doesn't know
    other_days = np.empty(len(right))
    for day in DECEMBER_DAYS:
        here = day_of_try == day
        other_days[here] = best_factor(points[~here], right_place[~here])
    factor = best_factor(points, right_place)
    versions = {"as it is": np.ones(len(right)), "corrected": np.full(len(right), factor),
                "corrected with the other three days": other_days}
    summary, all_groups = [], []
    for name, factors in versions.items():
        sure = to_percent(points, factors[:, None]).max(axis=1)
        high = sure >= 0.9
        summary.append({
            "confidence": name, "factor": " ".join(dict.fromkeys(f"{value:.3f}" for value in factors)),
            "tries": len(right), "average_sure": round(100 * sure.mean(), 1), "right_of_100": round(100 * right.mean(), 1),
            "tries_90_percent_sure": int(high.sum()), "right_of_100_when_90_percent_sure": round(100 * right[high].mean(), 1),
        })
        all_groups += [{"confidence": name, **group} for group in groups(sure, right)]
    pd.DataFrame(summary).to_csv("results/confidence.csv", index=False, lineterminator="\n")
    pd.DataFrame(all_groups).to_csv("results/confidence_groups.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(summary).T.to_string(header=False))
    print(pd.DataFrame(all_groups).to_string(index=False))
