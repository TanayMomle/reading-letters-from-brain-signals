"""Looks for ways to guess the character without the brain signals.

    python src/shortcut.py

Writes results/shortcut.csv and results/characters_per_block.csv.

If a character comes only in some blocks, or always at the same place in a block, a model could
learn the recording and not the letter. All tries must be given in the order they were recorded.
"""
import numpy as np
import pandas as pd

from days import PRACTICE_DAYS
from load import load_day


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


def full_rounds(characters, blocks):
    """share of rounds in which every character comes exactly once

    A round is as many tries in a row as there are characters. It starts again in every block.
    """
    tries = pd.DataFrame({"character": characters, "block": blocks})
    size = tries["character"].nunique()
    tries["round"] = tries.groupby("block").cumcount() // size
    return (tries.groupby(["block", "round"])["character"].nunique() == size).mean()


def right_if_round_is_remembered(size):
    """share of tries that are right when characters that already came in the round are ruled out

    With 3 characters the first guess has 3 choices, the second 2 and the last 1.
    """
    return sum(1 / choices for choices in range(1, size + 1)) / size


if __name__ == "__main__":
    rows, tables = [], []
    for day in PRACTICE_DAYS:
        _, characters, blocks = load_day(day)
        table = characters_per_block(characters, blocks)
        tables.append(table.T.assign(day=day).set_index("day", append=True).swaplevel())
        rows.append({
            "day": day,
            "blocks": table.shape[1],
            "fewest_characters_in_a_block": int((table > 0).sum().min()),
            "fewest_tries_of_a_character_in_a_block": int(table.to_numpy().min()),
            "most_tries_of_a_character_in_a_block": int(table.to_numpy().max()),
            "right_if_only_block_known": right_if_only_block_known(table),
            "right_if_only_place_known": right_if_only_place_known(characters, blocks),
            "same_as_previous": same_as_previous(characters, blocks),
            "rounds_with_every_character_once": full_rounds(characters, blocks),
            "right_if_round_is_remembered": right_if_round_is_remembered(len(table)),
        })
    result = pd.DataFrame(rows)
    result.to_csv("results/shortcut.csv", index=False, float_format="%.4f", lineterminator="\n")
    pd.concat(tables).to_csv("results/characters_per_block.csv", lineterminator="\n")
    print(result.T.to_string(header=False))
