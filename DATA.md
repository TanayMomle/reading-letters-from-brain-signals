# Data

## Source and licence

The data is from Willett and others, "High-performance brain-to-text communication via handwriting",
Nature 2021 (doi 10.1038/s41586-021-03506-2). The licence is CC0, which means that everybody may use it
for free.

- Zenodo: https://zenodo.org/records/4695519/files/handwritingBCIData.tar.gz (1,408,201,020 bytes, MD5
  `38b804d8bd271bd5981c7fda7f925eb8`)
- Dryad: doi 10.5061/dryad.wh70rxwmv (needs a login)

All data comes from one man, called T5 in the paper. He is paralysed from an injury of the spinal cord
in the neck. 192 electrodes (tiny sensors) in the hand area of his brain recorded the signals while he
tried to write.

This project uses only the data and the paper. No code of the Stanford authors is used.

## Get the data

Install the project first (see "Run it" in the [README](README.md)) and stay in the same PowerShell window. The first
command downloads 1.4 GB into the folder `data`, and the second one unpacks what the project needs (about 2 minutes, 60 MB):

```
curl.exe -L --create-dirs -o data/handwritingBCIData.tar.gz https://zenodo.org/records/4695519/files/handwritingBCIData.tar.gz
python src/unpack.py
```

`unpack.py` checks the MD5 (a fingerprint of the file) first. The practice days go to `data/<day>/singleLetters.mat`. The closed
days go into `data/closed-days.zip` without being read. The folder `data` is not in git.

## Make every result again

Each command writes its tables or pictures into `results`. Some of them read a table of an earlier command, so keep this
order:

```
python src/timing.py
python src/counts.py
python src/shortcut.py
python src/drift.py
python src/picture.py
python src/choose_signals.py
python src/choose_ways.py
python src/compare_ways.py
python src/mark1.py
python src/mistakes.py
python src/cheating.py
python src/next_day.py
python src/repair.py
python src/confidence.py
python src/charts.py
python src/fair_test.py data/rehearsal t5.2020.01.06
python src/fair_test.py data/fair_test t5.2020.01.08 t5.2020.01.13 t5.2020.01.15
python src/look_back.py
python src/page_examples.py
python src/make_page.py
```

In the first runs no script took longer than 2 minutes. In a later run a game was open for a part of the time. Then all 20
commands together took 38 minutes, and `repair.py` alone 23. After the last command `git status` has to show no changed
file.

The fair test counts one time, so `fair_test.py` never writes into a folder that exists. The two lines with `fair_test.py`
write into `data`. These two commands compare their tables with the real ones, and they have to print nothing:

```
git diff --no-index results/rehearsal data/rehearsal
git diff --no-index results/fair_test data/fair_test
```

The last script writes the web page `docs/index.html`.

## Days

| Use | Days | Tries per character |
| --- | --- | --- |
| Practice | 8 May 2019 | 27 |
| Practice | 25 November, 9, 11, 18 and 20 December 2019, 6 January 2020 | 10 |
| Closed until the final test | 8, 13 and 15 January 2020 | 10, from the readme of the data |

The 31 characters are the letters a to z, the comma, the apostrophe, the question mark, `tilde` (his sign
for a full stop) and `greaterThan` (his sign for a space).

## One try

1. A character appears on the screen over a red square. He waits.
2. After 1.5 to 3 seconds the square turns green. This is the go sign, and he tries to write.
3. About 1 second later the next character appears.

A try has 201 time steps of 10 milliseconds. The go sign is at step 51 when counting from 1, so a try
starts 0.5 seconds before the go sign. The next character appears about 1 second after the go sign, so
the last half second of a try was recorded while the next character was already on the screen.
`python src/timing.py` checks this and writes `results/timing.csv`.

## Variables in singleLetters.mat

A spike is a short electrical pulse of a nerve cell. A spike is counted when the voltage falls below
-3.5 times its usual size (the root mean square). This limit stayed the same during one day, but it
is different from day to day.

| Variable | Meaning | Unit | Used |
| --- | --- | --- | --- |
| neuralActivityCube_a and so on | signals of one character: tries x 201 steps x 192 electrodes | spikes in 10 ms | yes |
| characterCues | character of each try, in recorded order | name | yes |
| goPeriodOnsetTimeBin | step of the go sign of each try | step, counted from 1 | yes |
| blockNumsTimeSeries | block of each time step | block number | yes |
| delayPeriodOnsetTimeBin | step at which the character appears | step, counted from 1 | only to check the timing |
| neuralActivityTimeSeries | the whole recording: steps x 192 electrodes | spikes in 10 ms | only to check the timing |
| clockTimeSeries | clock, starts at 0 in every block | seconds | only to check the timing |
| blockList | block numbers of the day | block number | no |
| blockStartDates | start time of each block | date and time | no |
| meansPerBlock | average of each electrode in each block | spikes in 10 ms | no |
| stdAcrossAllData | spread of each electrode after taking away the block average | spikes in 10 ms | no |
| arrayGeometryMap | place of each electrode on its array | electrode number | no |

The readme of the data calls the go sign `goCueOnsetTimeBin` and the start of the wait
`delayCueOnsetTimeBin`. The files use the names in the table.

## What was left out

- 8 May 2019 has 27 tries called `doNothing`, where he had to sit still. They are no character, so
  `src/load.py` leaves them out.
- The archive also holds sentences, straight lines (3 June 2019), files made by the authors and a
  language model. They were not unpacked, because the project reads single letters and because some
  of these files hold signals of the closed days.
