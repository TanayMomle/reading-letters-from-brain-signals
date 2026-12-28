"""Compares docs/index.html with the tables in results/. The tables are read here again, without the code of the page."""
import base64
import csv
import json
import re
from pathlib import Path

import numpy as np
import pytest

from make_page import make_page

PAGE = Path("docs/index.html").read_text(encoding="utf-8")


def rows(name):
    with open(f"results/{name}.csv", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def data(name):
    return json.loads(re.search(rf'<script type="application/json" id="{name}">(.*?)</script>', PAGE, re.S)[1])


def numbers(values):
    """Plotly may pack a list of numbers into text"""
    return np.frombuffer(base64.b64decode(values["bdata"]), values["dtype"]).tolist() if isinstance(values, dict) else values


def visible(page):
    page = re.sub(r"<(style|script|title).*?</\1>|<!--.*?-->", " ", page, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", page))


def test_the_page_was_made_from_the_tables_of_today():
    assert PAGE == make_page()


def test_each_mark_is_on_the_page_with_its_result():
    cells = [re.findall(r"<td.*?>(.*?)</td>", re.sub(r"</?span>", "", row)) for row in re.findall(r"<tr><td>.*?</tr>", PAGE)]
    marks = [row for row in rows("mark1") + rows("fair_test/marks") if row["needed"]]
    expected = [[str(int(float(row["needed"]))), f"{row['right_of_100']} ({row['right']} of {row['tries']})",
                 "passed" if row["passed"] == "True" else "failed"] for row in marks]
    assert [row[1:] for row in cells] == expected
    assert [row[3] for row in cells] == ["passed", "passed", "failed", "passed"]


def test_every_character_shows_the_saved_try():
    tries, top, signals = data("tries"), rows("page/top_five"), rows("page/signals")
    assert len(tries) == 31
    for character, shown in tries.items():
        five = [row for row in top if row["character"] == character]
        assert shown["percent"] == [float(row["percent"]) for row in five]
        right = five[0]["guess"] == character
        assert shown["sentence"].count("wrong") == (not right) and shown["sentence"].count("that is right.") == right
        assert (shown["colours"][0] != shown["colours"][1]) == (not right)
        saved = [[float(value) for name, value in row.items() if name.startswith("electrode_")] for row in signals if row["character"] == character]
        assert shown["signals"] == saved


def test_the_lines_and_bars_have_the_numbers_of_the_tables():
    figures = data("figures")
    same = [row for row in rows("next_day") if row["last_training_day"] == "t5.2019.11.25"]
    line = figures["days"]["data"][-1]
    assert numbers(line["x"]) == [int(row["days_between"]) for row in same]
    assert numbers(line["y"]) == [float(row["right_of_100"]) for row in same]
    together = [row for row in rows("repair") if row["day"] == "all four days"]
    only_new, repaired = figures["repair"]["data"]
    assert numbers(only_new["y"]) == [float(row["right_of_100"]) for row in together if row["way"] == "only new examples"]
    assert numbers(repaired["y"]) == [float(row["right_of_100"]) for row in together if row["way"] == "no repair" or row["way"] == "repair" and row["weight"] == "10"]
    assert numbers(figures["mistakes"]["data"][0]["x"]) == [int(row["mistakes"]) for row in rows("common_mistakes") if int(row["mistakes"]) >= 2]
    characters = {row["character"]: [float(value) for name, value in row.items() if name.startswith("like_")] for row in rows("look_back/characters")}
    others, y, x = (numbers(part["y"]) for part in figures["alike"]["data"])
    assert (y, x) == (characters.pop("y"), characters.pop("x"))
    assert others == pytest.approx(np.mean(list(characters.values()), axis=0), abs=0.0051)


def test_no_number_in_the_text_is_typed_by_hand():
    # the name T5, the unit, the ends of a scale and the sources are no results
    text = visible(Path("src/page.html").read_text(encoding="utf-8").split('<section id="sources">')[0])
    for allowed in ("T5", "of 100", "where 1 is the same shape and 0 is nothing"):
        text = text.replace(allowed, "")
    assert re.findall(r"\d+", text) == []


def test_numbers_that_the_page_works_out():
    text = visible(PAGE)
    # 85 of 100 of 651 tries are 553.35, so 554 are needed and 537 are right
    assert "missed its goal by 17 of 651 tries" in text
    # 494 and 537 of 651 later tries
    assert "from 75.9 to 82.5" in text
    # 837 - 770
    assert "67 of 837 tries wrong" in text


def test_every_chart_has_one_sentence_and_a_text_for_blind_readers():
    charts = re.findall(r'<div class="chart" id="\w+" role="img" aria-label="([^"]+)"></div>\s*<figcaption>(.*?)</figcaption>', PAGE, re.S)
    assert len(charts) == PAGE.count('class="chart"') == 6
    for label, caption in charts:
        assert len(label) > 20
        assert len(re.findall(r"\.(?:\s|$)", caption)) == 1


def test_the_page_is_small():
    assert len(PAGE.encode()) < 1_000_000
