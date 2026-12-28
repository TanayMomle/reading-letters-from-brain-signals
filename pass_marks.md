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
