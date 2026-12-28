"""Makes a made-up day in the format of the real files, where the right answers are known."""
import numpy as np
from scipy.io import savemat

ELECTRODE = {"a": 0, "b": 1, "c": 2}


def make_day(folder, day, characters, blocks, written=None):
    """Each character makes its own electrode loud after the go sign.

    written says what the hand really does. Where it differs from the character, a good model must
    guess what was written, so that try counts as wrong.
    """
    chance = np.random.default_rng(0)
    tries = []
    for character in written or characters:
        spikes = chance.poisson(1, size=(201, 4))
        if character in ELECTRODE:
            spikes[60:140, ELECTRODE[character]] += 5
        tries.append(spikes.astype(np.uint8))
    file = {
        "neuralActivityTimeSeries": np.concatenate(tries),
        "blockNumsTimeSeries": np.repeat(blocks, 201).reshape(-1, 1),
        "goPeriodOnsetTimeBin": (np.arange(len(tries)) * 201 + 51).reshape(-1, 1),
        "characterCues": np.array(characters, dtype=object).reshape(-1, 1),
    }
    for character in set(characters):
        file["neuralActivityCube_" + character] = np.stack([t for t, cue in zip(tries, characters) if cue == character])
    (folder / day).mkdir()
    savemat(folder / day / "singleLetters.mat", file)
