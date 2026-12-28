# Reading letters from brain signals

A man is paralysed and can't move his hand. He tries to write single letters, and 192 electrodes (tiny
sensors) in his brain record the signals. This program says which of 31 characters he tried to write. The
signals change from day to day, so it also measures how fast the program gets worse and how a few new letters
repair it. It reads the signals of a hand movement that he tries to make. It can't read thoughts.

## Result

The goals were written down before the data was downloaded. Three days stayed closed until the code was frozen. Then the
test ran one time. Three of four goals were reached.

| Goal (right of 100) | Needed | Result | Reached |
| --- | --- | --- | --- |
| Same day (8 May 2019) | 90 | 92.0 | yes |
| New days, nothing new learned | 70 | 76.0 | yes |
| New days, repaired with 3 examples of each character | 85 | 82.5 | no |
| Right when at least 90 percent sure, new days | 90 | 93.7 | yes |

Guessing gives 3.2. The paper got 94.1 on one day with its own method.

The repair helps, but too little. A look after the test found two reasons. The signals of x and y differ from December,
and three new examples don't outweigh the 87 old ones. The second half of the last day is much worse, and its cause was not
found. All rules and results are in [pass_marks.md](pass_marks.md).

## The score falls with time

![Right of 100 against the days since the last training day](results/days_apart.png)

One model gets 71.6 of 100 after 14 days and 55.8 after 42 days.

## New examples repair it

![Right of 100 against the number of new examples](results/repair.png)

Three new examples of each character lift the score from 84.0 to 89.4 on four December days, and from 75.9 to 82.5
on the closed days.

## The model

Four ways were compared on five days. The nearest average letter got 78.1 of 100, the 5 most similar tries 72.8, and
logistic regression (a weight for each electrode and moment) 80.1. With copies of the training tries that are a little
faster, slower, earlier or later it got 85.4 and was chosen.

![Which characters get mixed up on 8 May 2019](results/mixed_up.png)

The most common are h with n, x with y and b with p.

## Is it cheating?

With mixed letter names in training, 3.3 of 100 are right. The half second before a letter appears gives 3.9. Both are
guessing. Remembering which characters already came would give 13.0, so each try is judged alone.

## Run it

You need Python 3.14 and PowerShell. [DATA.md](DATA.md) explains the data. The tests don't need it.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-page.txt
python -m pytest
python src/next_day.py
```

Other scripts in `src` name their command at the top. The tables are in [results](results).

## Limits

- All data comes from one man, and nothing runs live.
- It needs the average signal of a whole block.
- A small trial elsewhere had already used the practice days. Only the closed days are a clean test.
- On new days the model is too sure: 83.8 percent, with 76.0 of 100 right.

## Source and licence

Data and idea: Willett and others, "High-performance brain-to-text communication via handwriting",
Nature 2021. The data is CC0. The code was written from scratch (MIT licence).
