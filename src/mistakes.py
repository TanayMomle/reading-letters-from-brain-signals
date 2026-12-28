"""Shows which characters get mixed up on 8 May 2019.

    python src/mistakes.py

Reads results/guesses_8_may.csv (from python src/mark1.py). Writes results/mixed_up.csv,
results/common_mistakes.csv and results/mixed_up.png.
"""
import string

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIGNS = {"comma": ",", "apostrophe": "'", "questionMark": "?", "tilde": "~", "greaterThan": ">"}
ORDER = [*string.ascii_lowercase, *SIGNS]


def mixed_up(characters, guesses, order=ORDER):
    """how often each character (row) was guessed as each character (column)"""
    table = pd.crosstab(pd.Series(characters, name="character"), pd.Series(guesses, name="guess"))
    return table.reindex(index=order, columns=order, fill_value=0)


def common_mistakes(table):
    """all pairs that were mixed up, the most common first, both directions added together"""
    both = table.to_numpy() + table.to_numpy().T
    first, second = np.triu_indices(len(table), 1)
    pairs = pd.DataFrame({
        "one": table.index[first], "other": table.index[second], "mistakes": both[first, second],
        "one_guessed_as_other": table.to_numpy()[first, second],
        "other_guessed_as_one": table.to_numpy()[second, first],
    })
    return pairs[pairs["mistakes"] > 0].sort_values("mistakes", ascending=False, kind="stable", ignore_index=True)


def draw(table, path):
    names = [SIGNS.get(name, name) for name in table.index]
    mistakes = table.to_numpy().copy()
    np.fill_diagonal(mistakes, 0)
    figure, axis = plt.subplots(figsize=(9, 9), layout="constrained")
    axis.imshow(mistakes, cmap="Blues", vmin=0, vmax=mistakes.max() * 1.3)
    for row, column in np.argwhere(table.to_numpy() > 0):
        on_diagonal = row == column
        dark = not on_diagonal and mistakes[row, column] > mistakes.max() / 2
        axis.text(column, row, table.iat[row, column], ha="center", va="center", fontsize=8,
                  color="white" if dark else "#9a9a9a" if on_diagonal else "#191919")
    axis.set_xticks(range(len(names)), names)
    axis.set_yticks(range(len(names)), names)
    axis.set_xticks(np.arange(len(names)) - 0.5, minor=True)
    axis.set_yticks(np.arange(len(names)) - 0.5, minor=True)
    axis.grid(which="minor", color="#ececec", linewidth=0.7)
    axis.tick_params(which="both", length=0)
    axis.tick_params(top=True, labeltop=True, bottom=False, labelbottom=False)
    axis.spines[:].set_visible(False)
    axis.set_xlabel("What the model guessed", color="#666666")
    axis.xaxis.set_label_position("top")
    axis.set_ylabel("What he tried to write", color="#666666")
    axis.set_title("Grey: right guesses of 27 tries. Blue: mistakes.", fontsize=11, pad=12)
    figure.savefig(path, dpi=130)


if __name__ == "__main__":
    guesses = pd.read_csv("results/guesses_8_may.csv")
    table = mixed_up(guesses["character"], guesses["guess"])
    table.to_csv("results/mixed_up.csv", lineterminator="\n")
    pairs = common_mistakes(table)
    pairs.to_csv("results/common_mistakes.csv", index=False, lineterminator="\n")
    draw(table, "results/mixed_up.png")
    print("mistakes:", pairs["mistakes"].sum(), "in", len(pairs), "pairs")
    print(pairs.head(12).to_string(index=False))
    right = pd.Series(np.diag(table), index=table.index).sort_values()
    print("fewest right of 27:", right.head(8).to_dict(), "| all 27 right:", list(right.index[right == 27]))
