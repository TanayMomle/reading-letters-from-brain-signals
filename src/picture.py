"""Draws the average signal of three letters on 8 May 2019.

    python src/picture.py

Writes results/three_letters.png.
"""
import matplotlib
import numpy as np

from load import GO_STEP, STEP_SECONDS, load_day

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DAY = "t5.2019.05.08"
# the first three letters of the alphabet, so that nobody picked them for their looks
LETTERS = ["a", "b", "c"]
# three colours that colour-blind people can tell apart
COLOURS = ["#257de0", "#f47230", "#00b894"]
# 0.1 seconds. One step has about 5 spikes in all 27 tries together, which is too few for a calm line.
WINDOW = 10


def average_curve(tries, window=WINDOW):
    """average spikes per second (time x electrodes) over all tries, as a moving average over time"""
    average = tries.mean(axis=0) / STEP_SECONDS
    total = np.cumsum(np.vstack([np.zeros(average.shape[1]), average]), axis=0)
    return (total[window:] - total[:-window]) / window


def most_different(curves, count):
    """the electrodes with the largest average distance between the highest and the lowest curve"""
    distance = (np.max(curves, axis=0) - np.min(curves, axis=0)).mean(axis=0)
    return np.argsort(distance)[::-1][:count]


def draw(curves, electrodes, path):
    # the middle of the window, in seconds after the go sign
    seconds = (np.arange(len(curves[0])) + WINDOW / 2 - GO_STEP) * STEP_SECONDS
    grey, light = "#666666", "#e4e4e4"
    figure, axes = plt.subplots(1, len(electrodes), figsize=(11, 4), layout="constrained")
    for axis, electrode in zip(axes, electrodes):
        for curve, letter, colour in zip(curves, LETTERS, COLOURS):
            axis.plot(seconds, curve[:, electrode], color=colour, linewidth=2, label=letter)
        axis.axvline(0, color=grey, linewidth=1.5, linestyle=(0, (6, 4)), zorder=1)
        axis.set_title(f"Electrode {electrode + 1}", loc="left", fontsize=11)
        # some room above the curves for the name of the dashed line
        axis.set_ylim(0, 1.12 * max(curve[:, electrode].max() for curve in curves))
        axis.set_xlim(-0.5, 1.5)
        axis.set_xticks([-0.5, 0, 0.5, 1, 1.5])
        axis.grid(axis="y", color=light, linewidth=1)
        axis.set_axisbelow(True)
        axis.spines[["top", "right"]].set_visible(False)
        axis.spines[["left", "bottom"]].set_color(light)
        axis.tick_params(colors=grey, length=0)
        axis.annotate("go sign", (0, 1), xycoords=("data", "axes fraction"), xytext=(5, 0),
                      textcoords="offset points", va="top", color=grey, fontsize=9)
    figure.supxlabel("Seconds after the go sign", fontsize=10, color=grey)
    figure.supylabel("Spikes per second, average of 27 tries", fontsize=10, color=grey)
    figure.suptitle("The same electrode reacts differently to a, b and c", fontsize=13)
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside right upper", title="Letter", frameon=False)
    figure.savefig(path, dpi=150)


if __name__ == "__main__":
    signals, characters, _ = load_day(DAY)
    curves = [average_curve(signals[characters == letter]) for letter in LETTERS]
    electrodes = most_different(curves, 3)
    draw(curves, electrodes, "results/three_letters.png")
    print("electrodes:", (electrodes + 1).tolist())
