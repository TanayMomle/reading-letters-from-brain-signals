import pandas as pd

import charts


def test_each_chart_shows_the_right_points(tmp_path, monkeypatch):
    shown = []
    draw = charts.with_range
    monkeypatch.setattr(charts, "with_range", lambda axis, across, table, colour: shown.append(
        [table[across].tolist(), table["right_of_100"].tolist()]) or draw(axis, across, table, colour))
    numbers = {"low": 1, "high": 99}
    days = pd.DataFrame([
        {"last_training_day": "t5.2019.05.08", "days_between": 215, "right_of_100": 39, **numbers},
        {"last_training_day": "t5.2019.11.25", "days_between": 14, "right_of_100": 72, **numbers},
        {"last_training_day": "t5.2019.12.09", "days_between": 2, "right_of_100": 84, **numbers}])
    charts.draw_days(days, tmp_path / "days.png")
    rows = [("no repair", 0, 1, 50, 80), ("repair", 3, 1, 60, 85), ("repair", 3, 10, 70, 90), ("only new examples", 3, 1, 40, 75)]
    repair = pd.DataFrame([{"way": way, "new_rounds": rounds, "weight": weight, "right": right, "right_of_100": share,
                            "day": "all four days", **numbers} for way, rounds, weight, right, share in rows])
    charts.draw_repair(repair, tmp_path / "repair.png")
    # one model in the first chart. In the second, weight 10 has more right after 3 rounds than weight 1.
    assert shown == [[[14], [72]], [[0, 3], [80, 90]], [[3], [75]]]
    assert (tmp_path / "days.png").exists() and (tmp_path / "repair.png").exists()
