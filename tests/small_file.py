"""Makes a tiny singleLetters.mat with the same variables as the real files."""
import numpy as np
from scipy.io import savemat

CUES = ["b", "doNothing", "a", "b", "a"]
GO = [3, 9, 15, 23, 29]  # counted from 1
BLOCKS = [4] * 20 + [7] * 14  # 34 time steps, two blocks


def make_small_file(folder, day):
    """5 tries, 2 electrodes. A try has 4 time steps and its go sign is the third of them."""
    recording = np.arange(68, dtype=np.uint8).reshape(34, 2)
    file = {
        "neuralActivityTimeSeries": recording,
        "clockTimeSeries": np.concatenate([np.arange(20), np.arange(14)]).reshape(-1, 1) * 0.01,
        "blockNumsTimeSeries": np.array(BLOCKS, dtype=np.uint8).reshape(-1, 1),
        "goPeriodOnsetTimeBin": np.array(GO, dtype=np.int32).reshape(-1, 1),
        "delayPeriodOnsetTimeBin": np.array([1, 6, 12, 21, 27], dtype=np.int32).reshape(-1, 1),
        "blockList": np.array([[4], [7]], dtype=np.uint8),
        "blockStartDates": np.array([["08-May-2019 13:14:12"], ["08-May-2019 13:43:06"]], dtype=object),
        "characterCues": np.array(CUES, dtype=object).reshape(-1, 1),
    }
    for character in set(CUES):
        starts = [go - 3 for go, cue in zip(GO, CUES) if cue == character]
        file["neuralActivityCube_" + character] = np.stack([recording[s : s + 4] for s in starts])
    (folder / day).mkdir()
    savemat(folder / day / "singleLetters.mat", file)
