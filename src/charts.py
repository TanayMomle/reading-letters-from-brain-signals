"""Draws how the score falls with time and how new examples repair it.

    python src/charts.py

Reads results/next_day.csv and results/repair.csv. Writes results/days_apart.png and results/repair.png.
"""
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#b5b5b5", "#444444"
# one model stays the same for this chart: it learned from 8 May and 25 November (see pass_marks.md)
SAME_MODEL = "t5.2019.11.25"
# the model of 8 May alone is 201 days and more away, which would squeeze everything else to the left
MOST_DAYS = 50


def empty_chart(across):
    figure, axis = plt.subplots(figsize=(7.5, 4.2), layout="constrained")
    axis.set_ylim(0, 100)
    axis.set_xlabel(across, color=INK)
    axis.set_ylabel("Right of 100", color=INK)
    axis.grid(axis="y", color="#ececec")
    axis.set_axisbelow(True)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(length=0, colors=INK)
    axis.axhline(100 / 31, color=GREY, linewidth=1, linestyle=(0, (4, 3)))
    return figure, axis


def with_range(axis, across, table, colour):
    """a line with the range for chance at each point"""
    table = table.sort_values(across)
    up_and_down = [table["right_of_100"] - table["low"], table["high"] - table["right_of_100"]]
    axis.errorbar(table[across], table["right_of_100"], up_and_down, color=colour, linewidth=2, marker="o",
                  markersize=7, elinewidth=1, zorder=3)
    return table


def say(axis, across, up, text, **more):
    axis.annotate(text, (across, up), textcoords="offset points", color=INK, fontsize=9, **more)


def draw_days(table, path):
    figure, axis = empty_chart("Days since the last training day")
    near = table[table["days_between"] <= MOST_DAYS]
    for last, others in near[near["last_training_day"] != SAME_MODEL].groupby("last_training_day"):
        axis.plot(others["days_between"], others["right_of_100"], color=GREY, linewidth=1.2, marker="o", markersize=4)
    line = with_range(axis, "days_between", near[near["last_training_day"] == SAME_MODEL], BLUE)
    last = line.iloc[-1]
    say(axis, last["days_between"], last["right_of_100"], "one model,\nlearned up to\n25 November", xytext=(10, -12))
    say(axis, 28, 64, "grey: models that\nlearned up to a later day", xytext=(6, 8))
    axis.set_xlim(0, 50)
    say(axis, 0, 100 / 31, "guessing", xytext=(4, 4))
    figure.savefig(path, dpi=130)


def draw_repair(table, path):
    figure, axis = empty_chart("New examples of each character")
    table = table[table["day"] == "all four days"]
    before = table[table["way"] == "no repair"]
    # the weight that was chosen has the most right guesses after 3 rounds
    three = table[(table["way"] == "repair") & (table["new_rounds"] == 3)]
    repaired = table[(table["way"] == "repair") & (table["weight"] == three.loc[three["right"].idxmax(), "weight"])]
    for part, colour, text in ((pd.concat([before, repaired]), BLUE, "older days and\nnew examples"),
                               (table[table["way"] == "only new examples"], ORANGE, "only new examples")):
        end = with_range(axis, "new_rounds", part, colour).iloc[-1]
        say(axis, end["new_rounds"], end["right_of_100"], text, xytext=(10, 2 if colour == BLUE else -10))
    axis.set_xticks(range(6))
    axis.set_xlim(-0.2, 6.3)
    say(axis, 0, 100 / 31, "guessing", xytext=(0, 4))
    figure.savefig(path, dpi=130)


if __name__ == "__main__":
    draw_days(pd.read_csv("results/next_day.csv"), "results/days_apart.png")
    draw_repair(pd.read_csv("results/repair.csv"), "results/repair.png")
