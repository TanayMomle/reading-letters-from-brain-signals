# Reading letters from brain signals

A man is paralysed and can't move his hand. He tries to write single letters, and 192 electrodes (tiny
sensors) in his brain record the signals. This project will say which of 31 characters he tried to
write. The signals change from day to day, so it will also measure how fast the program gets worse and
how a few new letters can repair it.

The program reads the signals of a hand movement that he tries to make. It can't read thoughts.

## Where the project stands

Part 1 of 5 is done: the data is checked and the pass marks are fixed. There is no model yet, so there
is no score yet. The goals are in [pass_marks.md](pass_marks.md). They were pushed before the data was
downloaded.

## What the signals look like

![Average signal of three electrodes for the letters a, b and c](results/three_letters.png)

Each line is the average of 27 tries of one letter on 8 May 2019, and a high line means many spikes
(short electrical pulses of nerve cells). The same electrode reacts at different times and with different
strength to a, b and c. These three electrodes were chosen because the letters differ most there.

## What the data check found

The seven practice days have 2,697 tries: 837 on 8 May 2019 and 310 on each of the other six days.

- Every block (one recording run) holds all 31 characters equally often. Knowing only the block gives
  3.2 of 100 right, the same as guessing.
- The characters came in rounds, and each round has every character once. A program that remembers the
  round could get 13.0 of 100 right without any brain signal. So a model has to judge each try alone.
- Inside one day the average electrode changes by 18 to 33 percent in about 50 minutes, and by 53
  percent in 3.4 hours on 8 May. From one practice day to the next it is 29 to 61 percent. Noise alone
  gives 2 to 3 percent.
- No electrode is silent for a whole day, but some fade out. Electrodes 185 to 188 record almost the
  same signal on six of the seven days.
- The next character appears 1 second after the go sign, but a try goes on for 1.5 seconds. Its last
  half second can hold signals of the next character.

The tables are in [results](results).

## Run it

You need Python 3.14. The commands are for PowerShell on Windows, in the main folder.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

The tests don't need the data. [DATA.md](DATA.md) says how to get it (1.4 GB). These commands write the
tables and the picture:

```
python src/timing.py
python src/counts.py
python src/shortcut.py
python src/drift.py
python src/picture.py
```

## Limits

- All data comes from one man. Nothing here says how it works for other people.
- Nothing runs live. The recordings are finished files.
- The limit for counting a spike was set again on each day, so a part of the change between days can
  come from that setting.
- Three days (8, 13 and 15 January 2020) are locked and will be opened once, in the final test.

## Source and licence

Data and idea: Willett and others, "High-performance brain-to-text communication via handwriting",
Nature 2021. In the paper a nearest-neighbor method got 94.1 of 100 characters right on one day. The data
is free for everybody (CC0). The code in this project was written from scratch and has the MIT licence.
