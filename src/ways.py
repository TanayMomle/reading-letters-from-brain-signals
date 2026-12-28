"""The ways to guess a character, from simple to harder."""
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid

from settings import BRAKE, NEIGHBOURS


def average_letter():
    return NearestCentroid()


def nearest_neighbours(count=NEIGHBOURS):
    # nearer neighbours count more, which also settles a draw
    return KNeighborsClassifier(count, weights="distance")


def regression(brake=BRAKE):
    """learns one weight for each number of a try and each character

    The brake (alpha in scikit-learn) punishes large weights. A stronger brake learns less by heart.
    """
    # 1,000 rounds are far more than it needs. It stops by itself when the weights hardly change.
    return LogisticRegression(alpha=brake, max_iter=1000)
