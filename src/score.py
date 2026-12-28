"""Turns right guesses into a score with a range for chance."""
from scipy.stats import binomtest


def score(right, tries):
    """right of 100, and the range (Wilson) that holds the true value in about 95 of 100 cases"""
    chance = binomtest(int(right), int(tries)).proportion_ci(0.95, method="wilson")
    return {
        "right": int(right),
        "tries": int(tries),
        "right_of_100": round(100 * int(right) / int(tries), 1),
        "low": round(100 * float(chance.low), 1),
        "high": round(100 * float(chance.high), 1),
    }
