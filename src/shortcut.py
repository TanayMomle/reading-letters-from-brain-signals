"""Looks for ways to guess the character without the brain signals.

If a character comes only in some blocks, or always at the same place in a block, a model could
learn the recording and not the letter. All tries must be given in the order they were recorded.
"""
import numpy as np
import pandas as pd


def characters_per_block(characters, blocks):
    return pd.crosstab(pd.Series(characters, name="character"), pd.Series(blocks, name="block"))


def right_if_only_block_known(table):
    """share of tries that are right when every guess is the most common character of the block"""
    return table.max().sum() / table.to_numpy().sum()


def right_if_only_place_known(characters, blocks):
    """share of tries that are right when the guess comes from the same place in the other blocks"""
    tries = pd.DataFrame({"character": characters, "block": blocks})
    tries["place"] = tries.groupby("block").cumcount()
    right = 0.0
    for _, same_place in tries.groupby("place"):
        for block, character in zip(same_place["block"], same_place["character"]):
            others = same_place.loc[same_place["block"] != block, "character"].value_counts()
            best = others.index[others == others.max()]
            # when characters are equally common, the guess is one of them by chance
            right += (character in best) / max(len(best), 1)
    return right / len(tries)


def same_as_previous(characters, blocks):
    """share of tries with the same character as the try before, inside a block"""
    characters, blocks = np.asarray(characters), np.asarray(blocks)
    inside = blocks[1:] == blocks[:-1]
    return (characters[1:] == characters[:-1])[inside].mean()
