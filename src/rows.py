"""Gives the rows of numbers of one day, made with the chosen settings."""
from copies import changes, stretch
from load import load_day
from prepare import even_out, to_rows
from settings import END, PIECE, SMOOTH, SPEED_CHANGE, START, START_CHANGE


def load_even(day, folder="data"):
    signals, characters, blocks = load_day(day, folder)
    return even_out(signals, blocks), characters, blocks


def rows_of(even):
    return to_rows(even, START, END, SMOOTH, PIECE)


def copies_of(even, speed_change=SPEED_CHANGE, start_change=START_CHANGE):
    return [rows_of(stretch(even, *change)) for change in changes(speed_change, start_change)]
