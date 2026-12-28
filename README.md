# Reading letters from brain signals

A man is paralysed and can't move his hand. He tries to write single letters, and 192 electrodes (tiny
sensors) in his brain record the signals. This program says which of 31 characters he tried to write. The
signals change from day to day, so it also measures how fast the program gets worse and how a few new letters
repair it.

It reads the signals of a hand movement that he tries to make. It can't read thoughts.

## Results so far

On one day (8 May 2019) the program gets 92.0 of 100 characters right, and the goal was 90. Guessing gives 3.2.
The paper behind the data got 94.1 on one day with its own method and settings.

For new days, three closed days decide. They are still locked, and the code is frozen. The table shows a rehearsal on
6 January 2020. The rules are in [pass_marks.md](pass_marks.md).

| Goal for a new day | Needed | Rehearsal |
| --- | --- | --- |
| Nothing new learned | 70 of 100 | 79.0 |
| Repaired with 3 examples of each character | 85 of 100 | 85.7 |
| Right when at least 90 percent sure | 90 of 100 | 96.0 |

## The score falls with time

![Right of 100 against the days since the last training day](results/days_apart.png)

One model that learned up to 25 November 2019 gets 71.6 of 100 after 14 days and 55.8 after 42 days.

## New examples repair it

![Right of 100 against the number of new examples](results/repair.png)

On four December days, 3 new examples of each character lift the score from 84.0 to 89.4, and a model that knows only
these examples gets 76.3.

## The model

Four ways were compared on five days, with training and testing on different recording runs:

| Way | Right of 100 |
| --- | --- |
| Average letter: take the nearest average | 78.1 |
| Nearest neighbours: ask the 5 most similar tries | 72.8 |
| Logistic regression: a weight for each electrode and moment | 80.1 |
| The same with stretched copies of training tries | 85.4 |

The copies are a little faster, slower, earlier or later.

![Which characters get mixed up on 8 May 2019](results/mixed_up.png)

The most common mistakes are h with n, x with y and b with p. They look alike in print.

## Is it cheating?

- With mixed letter names in training, 3.3 of 100 are right. That is guessing.
- The half second before a letter appears gives 3.9, which is guessing too.
- The characters came in rounds of 31. Remembering the round would give 13.0, so each try is judged alone.

## Run it

You need Python 3.14 and PowerShell. [DATA.md](DATA.md) says how to get the data. The tests run without it.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python src/next_day.py
python src/repair.py
python src/charts.py
```

The tables are in [results](results).

## Limits

- All data comes from one man, and nothing runs live.
- The program uses the average signal of a whole block, which is known only after the block.
- A small trial outside this repository had already used these days. Only the closed days are a clean test.

## Source and licence

Data and idea: Willett and others, "High-performance brain-to-text communication via handwriting",
Nature 2021. The data is CC0. The code was written from scratch and has the MIT licence.
