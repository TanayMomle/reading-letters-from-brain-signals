# Reading letters from brain signals

A man is paralysed and can't move his hand. He tries to write single letters, and 192 electrodes (tiny
sensors) in his brain record the signals. This program says which of 31 characters he tried to write. The
signals change from day to day, so it also measures how fast it gets worse and how a few new letters
repair it. It reads the signals of a hand movement that he tries to make. It can't read thoughts.

The [web page](https://tanaymomle.github.io/reading-letters-from-brain-signals/) shows one real try of each character.

![The signals of one letter a and the five most likely characters](docs/page.png)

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
and three new examples don't outweigh the 87 old ones. The second half of the last day is worse, cause unknown.
The rules are in [pass_marks.md](pass_marks.md).

## The score falls with time

![Right of 100 by days since the last training](results/days_apart.png)

One model gets 71.6 after 14 days and 55.8 after 42.

## New examples repair it

![Right of 100 by number of new examples](results/repair.png)

Three new examples of each character lift the score from 84.0 to 89.4 on four December days, and from 75.9 to 82.5
on the closed days.

## The model

The best of [four ways](results/ways.csv) is logistic regression (a weight for each electrode and moment) with copies of
the training tries that are a little faster, slower, earlier or later. It got 85.4 of 100, and the nearest average letter 78.1.

![Which characters get mixed up on 8 May 2019](results/mixed_up.png)

The most common: h with n, x with y, b with p.

## Is it cheating?

With mixed letter names in training, 3.3 of 100 are right. The half second before a letter appears gives 3.9. Both are
guessing. Remembering which characters already came would give 13.0, so each try is judged alone.

## Run it

You need Git, Python 3.14 and PowerShell.

```
git clone https://github.com/TanayMomle/reading-letters-from-brain-signals.git
cd reading-letters-from-brain-signals
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-page.txt
python -m pytest
```

If activation is blocked, first run `Set-ExecutionPolicy -Scope Process RemoteSigned`. The tests don't need the data. [DATA.md](DATA.md) says how to get it and how to make every table in [results](results).

## Limits

- All data comes from one man.
- Nothing runs live. It needs the average of a whole recording run.
- A small trial elsewhere had already used the practice days. Only the closed days are a clean test.
- On new days the model is too sure: 83.8 percent, and 76.0 right.

## Source and licence

Data and idea: Willett and others, [High-performance brain-to-text communication via
handwriting](https://doi.org/10.1038/s41586-021-03506-2), Nature 2021. The data is CC0. The code is new (MIT licence).
