# Pass marks

These marks say what counts as good enough. They were written on 28 December 2026, before the data
was downloaded, so no data had been opened. The numbers come from the paper and from a guess. The
paper (Willett and others, Nature 2021) got 94.1 of 100 right for 31 characters on one day. The
other numbers are guesses.

The word "letter" here means any of the 31 characters in the data. Pure guessing gives 1 of 31,
which is 3.2 of 100.

## The days

- Practice days: 8 May, 25 November, 9, 11, 18 and 20 December 2019, and 6 January 2020.
- Closed days: 8, 13 and 15 January 2020. Nobody looks at them until the final test.

## The marks

1. Same day. On 8 May 2019, with training and testing on different blocks (a block is one recording
   run), at least 90 of 100 letters are right.
2. New day, nothing new learned. A model that knows only earlier days gets at least 70 of 100 right
   on the closed days, with all their letters counted together. It may use the average signal of a
   block, because that needs no letter names.
3. New day, short repair. With 3 new examples of each letter from the closed day, the model gets at
   least 85 of 100 right on the rest of that day. It also beats a model that knows only these 3
   examples.
4. Honest confidence. When the model of mark 2 says it is at least 90 percent sure, it is right in at
   least 90 of 100 cases.
5. The closed days are opened one time.

A mark that is missed is reported as missed. The marks are not changed after a result is known.

## How the closed days are locked

Added on 28 December 2026, after the download. `src/unpack.py` copied the three files from the archive
into `data/closed-days.zip`. Only their names and sizes were read.

| Closed day | Size of singleLetters.mat |
| --- | --- |
| 8 January 2020 | 4,622,285 bytes |
| 13 January 2020 | 4,584,388 bytes |
| 15 January 2020 | 4,332,183 bytes |

The SHA-256 of the zip (a fingerprint that changes when one byte changes) is
`3aa8fe4989a0a6b2bbc1ec5d267f50d0d52773fd3e9f44095a400b990bf66586`.

## How the models are chosen

Written on 28 December 2026, before a model of this project ran.

1. Settings are chosen only with 25 November and 9, 11, 18 and 20 December 2019. Each of these days
   has two blocks. A model learns from one block and is tested on the other, then the other way
   round. The score is the number of right guesses in all five days together (1,550 tries).
2. The settings of the signals (time window, smoothing, length of a piece) are chosen with the
   simplest way, the average letter. All ways get the same signals. So a harder way gets no help from
   this choice.
3. The time window ends 1.0 second after the go sign, because the next character appears then. A longer
   window is taken only if it is better by more than 2 of 100.
4. A harder way is taken only if it is better than the simpler one by more than 2 of 100. With 1,550
   tries, chance alone moves a score by about 2 of 100.
5. After that the choice is fixed and pushed. Then 8 May 2019 is measured one time for mark 1. It has 9
   blocks, and each block is tested by a model that learned from the other 8.
6. 6 January 2020 is not used here. It is the rehearsal day for the step from day to day.
7. A model judges every try alone. It never knows which characters came before, and it never gets the
   number of the round.

A small trial outside this repository had already run on all practice days, 8 May and 6 January too.
It showed that stretched copies of the tries help. So the scores on practice days are a bit too
friendly, and only the closed days are a clean test. The numbers of that trial are not in this project.

## The choice

Written on 28 December 2026, before 8 May was measured. The scores are from `results/ways.csv`.

| Way | Right of 100 on the five choice days | Range for chance |
| --- | --- | --- |
| Average letter | 78.1 | 76.0 to 80.1 |
| Nearest neighbours | 72.8 | 70.5 to 74.9 |
| Regression | 80.1 | 78.0 to 82.0 |
| Regression with stretched copies | 85.4 | 83.5 to 87.0 |

Chosen: regression with stretched copies. It is 7.2 of 100 better than the average letter, and the rule
asks for more than 2. Regression without copies is only 1.9 better than the average letter, so it would
have lost. All settings are in `src/settings.py`. They stay as they are for 8 May 2019.

## Results

| Mark | Needed | Result | Range for chance | Passed |
| --- | --- | --- | --- | --- |
| 1. Same day, 8 May 2019 | 90 of 100 | 92.0 of 100 (770 of 837) | 90.0 to 93.6 | yes |

Mark 1 was measured one time on 28 December 2026, after the choice was pushed (commit abf3c41). The table is
`results/mark1.csv`, made with `python src/mark1.py`.

## Settings stay fixed

Decided on 28 December 2026, after mark 1 was measured: the settings in `src/settings.py` and the way the signals are
prepared stay the same for all later parts.

Known limit: the smoothing repeats the first and the last step of the time window. The first step makes up 31
percent of the first piece, so one accidental spike there counts too much. This was found after mark 1 was measured. Whether
another smoothing would be better was not tested.

## From day to day

Written on 28 December 2026, before a model of this project was tested on another day than the one it learned from. The marks above
don't change. This section says exactly how they are measured.

1. Choices are made only with 9, 11, 18 and 20 December 2019. A model learns from all days before the test
   day. 6 January 2020 is the rehearsal day. It is measured one time, after all choices. Only then do the tables that
   list the days get their rows for 6 January.
2. Mark 2: one model learns from all seven practice days and then stays the same for all three closed days. All their
   tries count together. A second number without a mark: a model that also learns from the closed days before
   the test day.
3. Mark 3: the new examples are the first 3 rounds of the day (a round has every character once). They end with the try
   that brings the last character for the third time. The model learns from the seven practice days and these examples. It is
   tested on all later tries of that day, and the tries of all closed days count together. The opponent learns only from these 3
   rounds and their stretched copies.
4. Mark 4: "sure" is the highest probability that the model of mark 2 gives for a try. If it is never at least 90
   percent sure, the mark is missed. The number of tries with at least 90 percent is shown too.
5. New examples can count 1, 3 or 10 times as much as old ones. The weight with the most right guesses after 3 rounds is taken, on the
   second blocks of the four December days together. A draw goes to the smaller weight.
6. The confidence counts as honest if the average of "sure" and the share of right guesses differ by at most 2 of 100 on
   the four December days together (1,240 tries, where chance alone moves a score by about 2). If they differ more, all points of the
   model are multiplied by one number before they become percent. That number is the one with the smallest average penalty on these
   four days. The penalty of a try is the logarithm of the percent that the right character got, with a minus. No guess
   changes through this.
7. For the fall with time, one model stays the same. It learned from 8 May and 25 November 2019 and is tested on every later
   practice day.

A small trial outside this repository had already run these steps on the practice days, 6 January too. So the
rehearsal is not a clean test. The numbers of that trial are not in this project.

## The choices from day to day

Written on 28 December 2026, before 6 January 2020 was measured. All numbers are from the four December days.

- A new example counts 10 times as much as an old one. After 3 rounds this gave 554 of 620 right, and the weights 1 and 3
  gave 549 each. The difference is small and can be chance (`results/repair.csv`).
- The confidence was not honest. The model was 84.5 percent sure on average and right in 80.4 of 100 cases. The
  difference of 4.1 is more than 2, so all points are multiplied by 0.753 (`results/confidence.csv`).
- In the second number of mark 2, an earlier closed day counts like any other old day, with weight 1.

## Rehearsal

6 January 2020 was measured one time on 28 December 2026, after all choices were pushed (commit c611dba). The model
learned from the six practice days before it. The files are in `results/rehearsal`, made with
`python src/fair_test.py results/rehearsal t5.2020.01.06`.

| Mark | Needed | Rehearsal | Range for chance | Would pass |
| --- | --- | --- | --- | --- |
| 2. New day, nothing learned | 70 of 100 | 79.0 (245 of 310) | 74.2 to 83.2 | yes |
| 3. After 3 rounds | 85 of 100 | 85.7 (186 of 217) | 80.4 to 89.7 | yes, by 2 tries |
| 3. Opponent, only the 3 rounds | less than the model | 61.3 (133 of 217) | 54.7 to 67.5 | |
| 4. At least 90 percent sure | 90 of 100 | 96.0 (145 of 151) | 91.6 to 98.2 | yes |

151 of 310 tries were at least 90 percent sure. This is a rehearsal and no result for the marks. They are decided on the
closed days.

## Frozen

The code for the closed days is commit `982ee1ce339089a4c596b72a074bf9b24ed9be6b` of 28 December 2026. From here on no file in
`src`, no setting and no version in `requirements.txt` changes until the closed days are opened. This command
must print nothing:

```
git diff 982ee1c -- src requirements.txt
```

The test itself is one command:

```
python src/fair_test.py results/fair_test t5.2020.01.08 t5.2020.01.13 t5.2020.01.15
```

## Result of the fair test

The closed days were opened one time on 28 December 2026 at 19:29, with the frozen code. The tables in
`results/fair_test` were pushed as they came out (commit 84cb497). `git diff 982ee1c 84cb497 -- src requirements.txt`
prints nothing, so the code was the frozen one.

| Mark | Needed | Rehearsal | Closed days | Range for chance | Passed |
| --- | --- | --- | --- | --- | --- |
| 2. New day, nothing learned | 70 of 100 | 79.0 | 76.0 (707 of 930) | 73.2 to 78.7 | yes |
| 3. After 3 rounds | 85 of 100 | 85.7 | 82.5 (537 of 651) | 79.4 to 85.2 | no |
| 4. At least 90 percent sure | 90 of 100 | 96.0 | 93.7 (491 of 524) | 91.3 to 95.5 | yes |
| 5. Closed days opened one time | one time | | one time | | yes |

Mark 3 failed. It needed 554 of 651 right and has 537. The other half of mark 3 held: the repaired model beats the opponent that
knows only the 3 rounds.

Right of 100 for each closed day:

| | 8 January | 13 January | 15 January | All three |
| --- | --- | --- | --- | --- |
| Mark 2, one model for all days | 78.1 | 79.0 | 71.0 | 76.0 |
| Second number, also learned from the new days before | 78.1 | 82.9 | 81.3 | 80.8 |
| Mark 3, after 3 rounds | 85.7 | 87.6 | 74.2 | 82.5 |
| Opponent, only the 3 rounds | 71.4 | 74.2 | 73.3 | 73.0 |
| Mark 4, at least 90 percent sure | 95.1 | 96.1 | 89.5 | 93.7 |

What held and what got worse:

- Marks 2 and 4 passed, and both are lower than in the rehearsal (76.0 after 79.0, and 93.7 after 96.0).
- The repaired model has 82.5 after 85.7 in the rehearsal. 8 and 13 January are above 85, and 15 January is far below.
- The repair still helps. On the same 651 later tries the model without repair has 494 right, and the repaired one 537.
- Over all tries the model is still too sure: 83.8 percent on average, with 76.0 of 100 right. The correction from the December days
  was too small for these days.

## A look afterwards

This was done after the test, on the same day. It changes no result, and no setting was tried. `src/look_back.py` is a new
file, and the frozen files stay as they are. It opens the closed days again to compare their signals. The tables are in
`results/look_back`.

Two characters failed almost completely. With mark 2, y is right in 1 of 30 tries and x in 2 of 30. In the rehearsal two days before the first
closed day, y still had 9 of 10 and x had 2 of 10. The other 29 characters together have 704 of 870 right (80.9 of 100).

The signals of these two changed. The table compares the average signal of a character with its average on the four December days. 1 means
the same shape, 0 means nothing in common.

| Character | 6 January | 8 January | 13 January | 15 January |
| --- | --- | --- | --- | --- |
| y | 0.63 | 0.09 | -0.02 | -0.02 |
| x | 0.14 | 0.05 | -0.09 | -0.01 |
| average of the other 29 | 0.47 | 0.46 | 0.46 | 0.43 |

The electrodes work the same way for the other 29 characters, so broken electrodes don't explain this. T5 may have tried to write x and y in
another way from then on. The data can't show that, and the paper and the readme of the data don't mention it.

The authors of the paper write in a comment of their public example code (fwillett/handwritingBCI, file
`handwritingReconstructionExample.m`) that T5 changed his writing style for certain letters on different days. For 8 May 2019 they name
o and x. This fits the idea that he wrote x and y in another way from January on. It says nothing about y or about January 2020, so it is a
hint and no proof.

Why mark 3 failed. It was 17 tries short, and two things add up:

- x and y have only 14 of 42 right after the repair. A model that learned only from the new examples has 32 of 42. The seven old
  days hold 87 examples of each character, and 3 new ones that count 10 times are worth 30. So the old signals win.
- 15 January has 161 of 217 right, and the other two days have 376 of 434 (86.6 of 100). The loss is in its second block: 101 of 155 for mark 2, after 119 in
  the first block. Six electrodes lost at least three quarters of their spikes between the two blocks, but without them the model has 100
  of 155, so they are not the reason. A model that also learned from 8 and 13 January has 120 there. That points to signals that moved away from the
  practice days. The exact cause was not found.

Mixed-up characters. The most common pairs are g with y (16 times, always a y taken for a g), h with n (12), b with p (9) and u with w (9). On 8 May
the first three were h with n (11), x with y (8) and b with p (5). So two of the three pairs are the same. g with y never happened on 8 May.

The confidence. 524 of 930 tries are at least 90 percent sure, and 33 of them are wrong. 13 of these 33 are a y and one is an x. In the groups between 50 and 90 percent the
model is 10 to 17 of 100 too sure (`results/look_back/confidence.csv`).

What a next version would need, and nobody has tested it here: a repair that notices when a character no longer fits its old signals and
then drops the old examples of this character, and training on the newest days first. It needs new days for a clean test, because these three are open now.
