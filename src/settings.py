"""The chosen settings. They were chosen on the five choice days, the last two on the four December days
(see pass_marks.md)."""

# Time steps of 10 milliseconds, chosen with python src/choose_signals.py.
START = 0
# A window up to 1.5 seconds was at most 0.9 of 100 better, and the next character appears at 1.0 second.
END = 100
# 210 milliseconds had the best score for a window of 1.0 second (1,211 of 1,550 right).
SMOOTH = 21
# Pieces of 50 milliseconds had exactly the same score and need twice as many numbers.
PIECE = 10

# The settings of the ways, chosen with python src/choose_ways.py.
# 5 had the best score (1,128 of 1,550). A training block has only 5 tries of each character.
NEIGHBOURS = 5
# 0.3 had the best score (1,241 of 1,550). Everything from 0.1 to 30 was within 9 tries of it.
BRAKE = 0.3
# Copies that are 10 percent faster or slower and start 100 milliseconds earlier or later had the best
# score (1,323 of 1,550). Changes of 20 percent or of 50 milliseconds were 0.6 to 3.2 of 100 worse.
SPEED_CHANGE = 0.1
START_CHANGE = 10

# How much a new example counts next to an old one, chosen with python src/repair.py on the four December
# days. After 3 rounds the weight 10 had 554 of 620 right, and the weights 1 and 3 had 549. So it matters little.
NEW_WEIGHT = 10

# On the four December days the model was 84.5 percent sure on average and right in 80.4 of 100 cases. All
# its points are multiplied by this number before they become percent (python src/confidence.py).
SURENESS = 0.753
