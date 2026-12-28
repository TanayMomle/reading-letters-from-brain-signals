# Reading letters from brain signals

A man is paralysed and can't move his hand. He tries to write single letters, and 192 electrodes (tiny
sensors) in his brain record the signals. This program says which of 31 characters he tried to write.
The signals change from day to day, so later parts will measure how fast it gets worse and how a few new
letters repair it.

It reads the signals of a hand movement that he tries to make. It can't read thoughts.

## Result so far

Trained and tested on the same day (8 May 2019), the program gets 92.0 of 100 characters right (770 of
837, range for chance 90.0 to 93.6). The goal was 90, and guessing gives 3.2. The day was measured one time,
after the model was chosen on other days. The rules are in [pass_marks.md](pass_marks.md).

The paper behind the data got 94.1 of 100 on one day with its own method (nearest neighbours) and settings,
so the two numbers are only roughly comparable. Parts 1 and 2 of 5 are done.

## Four ways to guess a letter

Right of 100 on five other days, 1,550 tries. A model learns from one block (one recording run) and is tested on the
other.

| Way | Right | Range for chance |
| --- | --- | --- |
| Average letter: take the nearest average | 78.1 | 76.0 to 80.1 |
| Nearest neighbours: ask the 5 most similar tries | 72.8 | 70.5 to 74.9 |
| Logistic regression: a weight for each electrode and moment | 80.1 | 78.0 to 82.0 |
| The same with stretched copies of training tries | 85.4 | 83.5 to 87.0 |

The copies are a little faster, slower, earlier or later, because he never writes at exactly the same speed.

## The mistakes

![Which characters get mixed up on 8 May 2019](results/mixed_up.png)

The most common mistakes are h with n (11), x with y (8) and b with p (5). In print these letters look
alike.

## Is it cheating?

- With mixed letter names in training, 3.3 of 100 are right. That is guessing.
- The half second before the go sign gives 18.5, because he already sees the letter. The half second before
  the letter appears gives 3.9, which is guessing.
- Without electrodes 185 to 188, which are nearly the same, it is 85.1 instead of 85.4.
- With 96 electrodes picked by chance it is 76.4, with 48 it is 57.1.

## What the data check found

- The characters came in rounds of 31. Remembering the round gives 13.0 of 100 without any signal, so each
  try is judged alone.
- From one practice day to the next the average electrode changes by 29 to 61 percent.

## Run it

You need Python 3.14 and PowerShell. [DATA.md](DATA.md) says how to get the data (1.4 GB). The tests run
without it.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python src/compare_ways.py
python src/mark1.py
python src/mistakes.py
python src/cheating.py
```

The tables are in [results](results).

## Limits

- All data comes from one man.
- Nothing runs live. The program uses the average of a whole block, which is known only after the block.
- A small trial outside this repository had already used these days. Only the three locked days (8, 13 and
  15 January 2020) are a clean test.

## Source and licence

Data and idea: Willett and others, "High-performance brain-to-text communication via handwriting",
Nature 2021. The data is CC0. The code was written from scratch and has the MIT licence.
