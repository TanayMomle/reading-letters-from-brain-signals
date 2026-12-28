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
