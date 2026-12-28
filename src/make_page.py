"""Writes the web page from the tables in results/.

    python src/make_page.py

Writes docs/index.html. The text is in src/page.html, and each number in it comes from a table.
"""
import html
import json
import re
from pathlib import Path
from string import Template

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from charts import MOST_DAYS, SAME_MODEL
from settings import NEW_WEIGHT

pio.templates.default = "none"  # the usual template would put 7 kB into every chart

BLUE, ORANGE, GREY, INK = "#24589f", "#c4540a", "#a0a0a0", "#111111"
SIGNS = {"questionMark": "question mark", "tilde": "~", "greaterThan": ">"}
ON_BUTTON = {"comma": ",", "apostrophe": "'", "questionMark": "?", "tilde": "~", "greaterThan": ">"}
IN_SENTENCE = {"comma": "a comma", "apostrophe": "an apostrophe", "questionMark": "a question mark"}
READ_OUT = {"tilde": "his sign for a full stop", "greaterThan": "his sign for a space"}
# pairs with a single mistake would triple the length of the chart
LEAST_MISTAKES = 2


def table(name):
    return pd.read_csv(f"results/{name}.csv")


def read_date(day):
    return pd.to_datetime(day, format="t5.%Y.%m.%d")


def shown(character):
    return SIGNS.get(character, character)


def day_text(day, year=True):
    date = read_date(day)
    return f"{date.day} {date:%B}" + (f" {date.year}" if year else "")


def chart(data, across, up, **layout):
    """a chart without a frame, with the font of the page. Dragging is off, so that a phone can scroll over it."""
    axis = {"fixedrange": True, "zeroline": False, "ticks": ""}
    return go.Figure(data, {
        "font": {"family": 'Charter, Cambria, "Times New Roman", serif', "size": 14, "color": INK}, "dragmode": False,
        "showlegend": False, "margin": {"l": 56, "r": 12, "t": 10, "b": 48}, "hoverlabel": {"bgcolor": "white"},
        "xaxis": {**axis, "showgrid": False, **across}, "yaxis": {**axis, "gridcolor": "#e4e4e4", "ticklabelstandoff": 6, **up}, **layout})


def line(part, across, colour, name, **more):
    return go.Scatter(x=part[across].tolist(), y=part["right_of_100"].tolist(), name=name, mode="lines+markers",
                      line={"color": colour, "width": more.pop("width", 2.5)}, marker={"size": more.pop("size", 8)},
                      hovertemplate="%{y} of 100<extra>" + name + "</extra>", **more)


def with_range(part, across, colour, name):
    up, down = part["high"] - part["right_of_100"], part["right_of_100"] - part["low"]
    return line(part, across, colour, name, error_y={
        "type": "data", "array": up.round(1).tolist(), "arrayminus": down.round(1).tolist(), "thickness": 1, "width": 0})


def note(x, y, text, **more):
    return {"x": x, "y": y, "text": text, "showarrow": False, "xanchor": "left", **more}


def tries_to_choose():
    """for each character what the two charts and the sentence need"""
    signals, top = table("page/signals"), table("page/top_five")
    tries = {}
    for character, five in top.groupby("character"):
        guesses, percent = five["guess"].tolist(), five["percent"].tolist()
        right = guesses[0] == character
        written, said = (IN_SENTENCE.get(name, shown(name)) for name in (character, guesses[0]))
        sentence = f"He tried to write {written}. The model says {said} with {percent[0]:.1f} percent, and that is "
        if right:
            sentence += "right."
        elif character in guesses:
            place = guesses.index(character)
            sentence += f"wrong. The right character has place {place + 1} with {percent[place]:.1f} percent."
        else:
            sentence += f"wrong. The right character is not among the first {len(five)}."
        tries[character] = {
            "signals": signals[signals["character"] == character].filter(like="electrode_").to_numpy().tolist(),
            "guesses": [shown(guess) for guess in guesses], "percent": percent,
            "colours": [BLUE if right else ORANGE] + [BLUE] * (len(five) - 1), "sentence": sentence,
            "signals_label": f"Heat map of the signals while he tried to write {written}. The model says {said}."}
    # letters first, then the signs
    return dict(sorted(tries.items(), key=lambda item: (len(item[0]) > 1, item[0])))


def draw_try(first, electrodes, seconds):
    pieces = len(first["signals"])
    wide = seconds / pieces
    heat = go.Heatmap(
        z=first["signals"], transpose=True, x0=wide / 2, dx=wide, y=electrodes, zmin=0, zmax=1, colorscale=[[0, "#ffffff"], [1, BLUE]],
        colorbar={"orientation": "h", "y": 1, "yanchor": "bottom", "thickness": 10, "len": 0.9, "tickvals": [0, 1], "ticks": "",
                  "ticktext": ["usual or less", "much more"], "outlinewidth": 1, "ticklabelposition": "outside top"},
        hovertemplate="%{y}, %{x:.2f} seconds: %{z}<extra></extra>")
    signals = chart(heat, {"title": {"text": "Seconds after the sign to start"}, "tickvals": [0, seconds / 2, seconds]},
                    {"title": {"text": f"{len(electrodes)} electrodes"}, "type": "category", "showticklabels": False, "autorange": "reversed"},
                    margin={"l": 30, "r": 12, "t": 44, "b": 48})
    bars = go.Bar(x=first["percent"], y=first["guesses"], orientation="h", marker={"color": first["colours"]}, width=0.6,
                  texttemplate="%{x:.1f}", textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x} percent<extra></extra>")
    # 118 leaves room for the number next to a bar of 100 percent
    top = chart(bars, {"range": [0, 118], "tickvals": [0, 50, 100], "title": {"text": "Percent"}},
                {"type": "category", "autorange": "reversed", "showgrid": False}, margin={"l": 108, "r": 8, "t": 44, "b": 48})
    return signals, top


def draw_days(near):
    lines = [line(part, "days_between", GREY, "learned up to " + day_text(last), width=1.2, size=5)
             for last, part in near[near["last_training_day"] != SAME_MODEL].groupby("last_training_day")]
    same = near[near["last_training_day"] == SAME_MODEL]
    lines.append(with_range(same, "days_between", BLUE, "one model, learned up to " + day_text(SAME_MODEL)))
    return chart(lines, {"title": {"text": "Days since the last training day"}, "rangemode": "tozero"},
                 {"title": {"text": "Right of 100"}, "range": [0, 100]})


def repair_lines(repair):
    """the repaired model from 0 new examples on, and the model that learned only from the new ones"""
    together = repair[repair["day"] == "all four days"]
    repaired = together[(together["way"] == "no repair") | (together["way"] == "repair") & (together["weight"] == NEW_WEIGHT)]
    return repaired.sort_values("new_rounds"), together[together["way"] == "only new examples"].sort_values("new_rounds")


def draw_repair(repaired, only_new):
    end, low_end = repaired.iloc[-1], only_new.iloc[0]
    return chart([with_range(only_new, "new_rounds", GREY, "only new examples"), with_range(repaired, "new_rounds", BLUE, "older days and new examples")],
                 {"title": {"text": "New examples of each character"}, "tickvals": [0, *only_new["new_rounds"].tolist()]},
                 {"title": {"text": "Right of 100"}, "range": [0, 100]},
                 annotations=[note(end["new_rounds"], end["high"], "older days and new examples", xanchor="right", yanchor="bottom"),
                              note(low_end["new_rounds"], low_end["low"], "only new examples", yanchor="top")])


def draw_mistakes(pairs):
    names = [f"{shown(one)} and {shown(other)}" for one, other in zip(pairs["one"], pairs["other"])]
    bars = go.Bar(x=pairs["mistakes"].tolist(), y=names, orientation="h", marker={"color": ORANGE}, width=0.6, texttemplate="%{x}",
                  textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x} times<extra></extra>")
    return chart(bars, {"title": {"text": "Mixed up, times"}, "range": [0, pairs["mistakes"].max() + 1], "showticklabels": False},
                 {"type": "category", "autorange": "reversed", "showgrid": False}, margin={"l": 132, "r": 12, "t": 10, "b": 40})


def likeness(characters):
    """one row for each day: y, x and the average of all other characters"""
    like = characters.set_index("character").filter(like="like_december_").T
    like.index = ["t5." + name.removeprefix("like_december_") for name in like.index]
    others = like.drop(columns=["x", "y"])
    return pd.DataFrame({"y": like["y"], "x": like["x"], "others": others.mean(axis=1).round(2)}), others.shape[1]


def draw_alike(like, other_count):
    days = [read_date(day) for day in like.index]
    across = [(day - days[0]).days for day in days]
    names = {"others": f"average of the other {other_count}", "y": "y", "x": "x"}
    lines = [go.Scatter(x=across, y=like[key].tolist(), name=names[key], mode="lines+markers", marker={"size": 9, "symbol": symbol},
                        line={"color": colour, "width": 2.5, "dash": dash}, hovertemplate="%{y}<extra>" + names[key] + "</extra>")
             for key, colour, dash, symbol in (("others", BLUE, "solid", "circle"), ("y", ORANGE, "solid", "circle"), ("x", ORANGE, "dot", "square"))]
    first, last = like.iloc[0], like.iloc[-1]
    return chart(lines, {"tickvals": across, "ticktext": [f"{day.day} {day:%b}" for day in days], "range": [-1.1, across[-1] + 0.6]},
                 {"title": {"text": "Like December"}, "range": [-0.2, 1], "zeroline": True, "zerolinecolor": "#888888"},
                 annotations=[note(across[0], first["y"], names["y"], xanchor="right", xshift=-9),
                              note(across[0], first["x"], names["x"], xanchor="right", xshift=-9),
                              note(across[-1], last["others"], names["others"], xanchor="right", yanchor="bottom", yshift=14)])


def mark_rows(mark1, marks):
    """the rows of the result, for the mark of one day and the three marks of the closed days"""
    named = marks.dropna(subset="needed").set_index("what")
    number = {name[:6]: re.findall(r"\d+", name)[-1] for name in named.index}
    goals = {"mark 2": "New days, nothing new learned", "mark 3": f"New days, repaired with {number['mark 3']} new examples of each character",
             "mark 4": f"New days, tries where the model is at least {number['mark 4']} percent sure"}
    rows = [(f"Same day, {day_text(mark1['day'])}", mark1)] + [(goals[name[:6]], row) for name, row in named.iterrows()]
    return "\n".join(
        f"<tr><td>{goal}</td><td>{int(row['needed'])}</td><td>{row['right_of_100']} <span>({row['right']} of {row['tries']})</span></td>"
        + ("<td>passed</td></tr>" if row["passed"] else '<td class="wrong">failed</td></tr>') for goal, row in rows)


def choices(names):
    return "\n".join(
        f'<label><input type="radio" name="character" value="{name}" aria-label="{READ_OUT.get(name, shown(name))}" autocomplete="off"'
        f'{" checked" if place == 0 else ""}><span>{html.escape(ON_BUTTON.get(name, name))}</span></label>' for place, name in enumerate(names))


def for_script(value):
    # a "</" inside the data would end the script
    return json.dumps(value, separators=(",", ":")).replace("</", "<\\/")


def make_page():
    tries = tries_to_choose()
    first = next(iter(tries.values()))
    top, guesses, marks = table("page/top_five"), table("fair_test/guesses"), table("fair_test/marks")
    mark1, cheating = table("mark1").iloc[0], table("cheating").set_index("check")["right_of_100"]
    signal_check = next(name for name in cheating.index if "after the go sign" in name)
    seconds = float(re.search(r"([\d.]+) second", signal_check)[1])
    electrodes = [name.replace("_", " ") for name in table("page/signals").filter(like="electrode_").columns]

    near = table("next_day").query("days_between <= @MOST_DAYS")
    same = near[near["last_training_day"] == SAME_MODEL]
    repaired, only_new = repair_lines(table("repair"))
    mark2, mark3 = marks.iloc[0], marks.set_index("what").filter(like="mark 3", axis=0).iloc[0]
    new_rounds = int(re.findall(r"\d+", marks["what"][2])[-1])
    after, alone = repaired.set_index("new_rounds").loc[new_rounds], only_new.set_index("new_rounds").loc[new_rounds]
    later = table("look_back/blocks")[["guess_in_later_tries", "later_tries"]].sum()
    pairs = table("common_mistakes").query("mistakes >= @LEAST_MISTAKES")
    characters = table("look_back/characters")
    changed = characters.set_index("character")
    like, other_count = likeness(characters)

    signals, top_five = draw_try(first, electrodes, seconds)
    figures = {"signals": signals, "top_five": top_five, "days": draw_days(near), "repair": draw_repair(repaired, only_new),
               "mistakes": draw_mistakes(pairs), "alike": draw_alike(like, other_count)}
    best = top[top["rank"] == 1]
    text = {
        "electrodes": len(electrodes), "characters": len(tries), "example_day": day_text(top["day"][0]),
        "practice_days": len(table("practice_days")), "first_right": int((best["guess"] == best["character"]).sum()),
        "first_sentence": first["sentence"], "signals_label": first["signals_label"],
        "piece_seconds": round(seconds / len(first["signals"]), 2), "top_count": len(first["guesses"]),
        "closed_days": guesses["day"].nunique(), "missing": -(-int(mark3["needed"]) * mark3["tries"] // 100) - mark3["right"],
        "later_tries": mark3["tries"], "guessing": round(100 * table("shortcut")["right_if_only_block_known"][0], 1),
        "same_model_day": day_text(SAME_MODEL), "first_score": same["right_of_100"].iloc[0], "first_days": same["days_between"].iloc[0],
        "last_score": same["right_of_100"].iloc[-1], "last_days": same["days_between"].iloc[-1],
        "days_label": "Line chart. One model that never learns again: " + ", ".join(
            f"{score} of 100 after {days} days" for score, days in zip(same["right_of_100"], same["days_between"])) + ".",
        "december_days": table("repair").query("way == 'no repair' and day != 'all four days'")["day"].nunique(), "new_rounds": new_rounds,
        "not_repaired": repaired["right_of_100"].iloc[0], "repaired": after["right_of_100"], "only_new": alone["right_of_100"],
        "repair_label": "Line chart. Right of 100 by the number of new examples. With the older days: " + ", ".join(
            f"{score} with {rounds}" for score, rounds in zip(repaired["right_of_100"], repaired["new_rounds"])) + ". Only the new examples: "
            + ", ".join(f"{score} with {rounds}" for score, rounds in zip(only_new["right_of_100"], only_new["new_rounds"])) + ".",
        "closed_not_repaired": round(100 * later["guess_in_later_tries"] / later["later_tries"], 1), "closed_repaired": mark3["right_of_100"],
        "may_day": day_text(mark1["day"]), "may_wrong": mark1["tries"] - mark1["right"], "may_tries": mark1["tries"],
        "least_mistakes": LEAST_MISTAKES,
        "mistakes_label": "Bar chart of mixed-up pairs. " + ", ".join(
            f"{shown(one)} and {shown(other)}: {count}" for one, other, count in zip(pairs["one"], pairs["other"], pairs["mistakes"])) + ".",
        "y_right": changed.loc["y", "guess"], "y_tries": changed.loc["y", "tries"], "x_right": changed.loc["x", "guess"],
        "x_tries": changed.loc["x", "tries"],
        "alike_label": "Line chart. Like December, for y, x and the average of the others. " + " ".join(
            f"{day_text(day, year=False)}: {row['y']}, {row['x']} and {row['others']}." for day, row in like.iterrows()),
        "mixed_names": cheating["mixed names"], "before_letter": cheating.filter(like="before the character appears").iloc[0],
        "round_score": round(100 * table("shortcut")["right_if_round_is_remembered"][0], 1),
        "average_sure": round(guesses["percent_sure"].mean(), 1), "closed_score": mark2["right_of_100"],
    }
    parts = {name: html.escape(str(value)) for name, value in text.items()}
    parts |= {"blue": BLUE, "orange": ORANGE, "choices": choices(tries), "mark_rows": mark_rows(mark1, marks), "tries": for_script(tries),
              "figures": for_script({name: json.loads(figure.to_json()) for name, figure in figures.items()})}
    return Template(Path("src/page.html").read_text(encoding="utf-8")).substitute(parts)


if __name__ == "__main__":
    page = make_page()
    Path("docs").mkdir(exist_ok=True)
    Path("docs/index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"docs/index.html has {len(page.encode()) / 1000:.0f} kB")
