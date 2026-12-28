"""The ways to guess a character, from simple to harder."""
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid

from settings import NEIGHBOURS


def average_letter():
    return NearestCentroid()


def nearest_neighbours(count=NEIGHBOURS):
    # nearer neighbours count more, which also settles a draw
    return KNeighborsClassifier(count, weights="distance")
