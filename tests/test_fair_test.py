import zipfile

import numpy as np
import pandas as pd
import pytest

import fair_test
from made_up_day import make_day
from unpack import fingerprint

FIRST, SECOND = "t5.2020.01.08", "t5.2020.01.13"


@pytest.fixture
def folder(tmp_path, monkeypatch):
    """two practice days, and a zip with two closed days that have other blocks and other numbers of tries"""
    monkeypatch.setattr(fair_test, "PRACTICE_DAYS", ["t5.2019.12.09", "t5.2020.01.06"])
    for day in fair_test.PRACTICE_DAYS:
        make_day(tmp_path, day, list("abc") * 4 + ["doNothing"], [1] * 6 + [2] * 7)
    # 12 tries in one block. Try 11 is a b, but he writes an a.
    make_day(tmp_path, FIRST, list("abccbabacabc"), [3] * 12, written=list("abccbabacaac"))
    # 15 tries in three blocks, all written right
    make_day(tmp_path, SECOND, list("abc") * 5, [8] * 6 + [12] * 3 + [40] * 6)
    with zipfile.ZipFile(tmp_path / "closed-days.zip", "w") as locked:
        for day in (FIRST, SECOND):
            path = tmp_path / day / "singleLetters.mat"
            locked.write(path, f"{day}/singleLetters.mat")
            path.unlink()
    monkeypatch.setattr(fair_test, "ZIP_SHA256", fingerprint(tmp_path / "closed-days.zip", "sha256"))
    return tmp_path


def test_made_up_days_give_the_known_answers(folder):
    # the days are given in the wrong order on purpose
    marks = fair_test.run(folder / "out", [SECOND, FIRST], folder)
    # 12 + 15 = 27 tries, and only try 11 of the first day is wrong. The first 9 tries of each day are the 3 rounds, so
    # 3 + 6 = 9 later tries are left, with the same one wrong.
    assert marks["right"].tolist()[:4] == [26, 26, 8, 8]
    assert marks["tries"].tolist()[:4] == [27, 27, 9, 9]
    # 8 of 9 is more than 85 of 100, but the opponent has 8 too, so mark 3 is missed
    assert marks["passed"].tolist()[:4] == [True, None, False, None]
    guesses = pd.read_csv(folder / "out" / "guesses.csv")
    wrong = guesses[guesses["guess"] != guesses["character"]]
    assert wrong[["day", "try", "block", "character", "guess"]].to_numpy().tolist() == [[FIRST, 11, 3, "b", "a"]]
    assert guesses["guess_repaired"].isna().tolist() == [True] * 9 + [False] * 3 + [True] * 9 + [False] * 6
    days = pd.read_csv(folder / "out" / "days.csv")
    assert days.loc[days["what"].str.startswith("mark 2"), ["day", "right", "tries"]].to_numpy().tolist() == [
        [FIRST, 11, 12], [SECOND, 15, 15]]


def test_it_runs_only_one_time(folder):
    (folder / "out").mkdir()
    with pytest.raises(SystemExit, match="already exists"):
        fair_test.run(folder / "out", [FIRST], folder)


def test_a_changed_zip_is_not_opened(folder, monkeypatch):
    monkeypatch.setattr(fair_test, "ZIP_SHA256", "0" * 64)
    with pytest.raises(SystemExit, match="Nothing was opened"):
        fair_test.run(folder / "out", [FIRST], folder)
    assert not (folder / "out").exists()


def test_a_practice_day_learns_only_from_the_days_before(folder, monkeypatch):
    learned = []
    learn = fair_test.learn
    monkeypatch.setattr(fair_test, "learn", lambda parts: learned.append([len(part[0]) for part in parts]) or learn(parts))
    fair_test.run(folder / "out", ["t5.2020.01.06"], folder)
    # one earlier day with 12 tries, 9 versions of each. Then the repair with 9 new tries, and the opponent.
    assert learned == [[108], [108, 81], [81]]


def test_a_day_without_three_rounds_stops_with_a_message(folder):
    make_day(folder, "t5.2019.12.20", list("abcabca"), [1] * 7)
    fair_test.PRACTICE_DAYS.append("t5.2019.12.20")
    with pytest.raises(SystemExit, match="fewer than 3 tries of b"):
        fair_test.run(folder / "out", ["t5.2019.12.20"], folder)


def table(guess, percent, repaired, only_new):
    return pd.DataFrame({"character": ["a"] * len(guess), "guess": list(guess), "percent_sure": percent,
                         "guess_with_earlier_new_days": list(guess), "guess_repaired": repaired, "guess_only_new": only_new})


def test_marks_are_passed_at_the_exact_limit():
    # mark 2: 7 of 10 is exactly 70. Mark 4: 90.00 percent counts as sure, and 9 of 10 are needed, but it is 2 of 3.
    guesses = table("aaaaaaabbb", [90, 95, 50, 50, 50, 50, 50, 99, 89.99, 50], [None] * 3 + ["a"] * 7, [None] * 3 + ["a"] * 6 + ["b"])
    marks = fair_test.measure(guesses)
    assert marks["right"].tolist() == [7, 7, 7, 6, 2]
    assert marks["tries"].tolist() == [10, 10, 7, 7, 3]
    assert marks["passed"].tolist() == [True, None, True, None, False]


def test_never_sure_means_mark_4_is_missed():
    marks = fair_test.measure(table("aa", [89.99, 20], ["a", "a"], ["a", "b"]))
    assert marks["tries"].tolist()[4] == 0
    assert marks["passed"].tolist()[4] is False
