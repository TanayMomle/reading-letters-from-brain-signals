"""Loads the single letters of one day."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

STEP_SECONDS = 0.01
# the green go sign comes at step 51 when counting from 1, which is index 50 in Python
GO_STEP = 50


def read_file(day, folder="data"):
    path = Path(folder) / day / "singleLetters.mat"
    if not path.exists():
        sys.exit(f"{path} is missing. DATA.md says how to download and unpack the data.")
    return loadmat(path)


def load_day(day, folder="data"):
    """gives signals (tries x time steps x electrodes), and the character and block of each try

    The tries are in the order they were recorded. A value is the number of spikes in one step.
    """
    file = read_file(day, folder)
    characters = np.array([str(cue[0]) for cue in file["characterCues"].ravel()])
    go = file["goPeriodOnsetTimeBin"].ravel()
    # the file counts time steps from 1
    blocks = file["blockNumsTimeSeries"].ravel()[go - 1]
    first = file["neuralActivityCube_" + characters[0]]
    signals = np.empty((len(characters), *first.shape[1:]), dtype=first.dtype)
    for character in np.unique(characters):
        # the tries inside a cube are in recorded order too
        signals[characters == character] = file["neuralActivityCube_" + character]
    # on 8 May 2019 he was also told to sit still, and that is no character
    written = characters != "doNothing"
    return signals[written], characters[written], blocks[written]
