"""Makes stretched copies of tries: a little faster or slower, a little earlier or later.

He never writes a letter at exactly the same speed. Copies are only for training tries.
"""
import numpy as np

from load import GO_STEP


def stretch(even, speed, later):
    """the same tries as if he wrote `speed` times as fast and began `later` time steps later"""
    last = even.shape[1] - 1
    steps = np.arange(even.shape[1]) - GO_STEP
    # where each step of the copy comes from. Outside the try, its first or last step is used.
    source = np.clip((steps - later) * speed + GO_STEP, 0, last)
    before = np.floor(source).astype(int)
    part = (source - before).astype(even.dtype)[None, :, None]
    return even[:, before] * (1 - part) + even[:, np.minimum(before + 1, last)] * part


def changes(speed_change, start_change):
    """all pairs of three speeds and three starts, without the unchanged one"""
    speeds, starts = (1 - speed_change, 1, 1 + speed_change), (-start_change, 0, start_change)
    return [(speed, later) for speed in speeds for later in starts if (speed, later) != (1, 0)]
