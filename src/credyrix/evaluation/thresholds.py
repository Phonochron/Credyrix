"""Choose a validation-only operating point for educational flagging."""

from credyrix.evaluation.metrics import classification


def choose(y, probabilities, grid):
    sweep = [
        {"threshold": value / 100, **classification(y, probabilities, value / 100)}
        for value in range(grid["start"], grid["stop"] + 1, grid["step"])
    ]
    return max(sweep, key=lambda row: (row["f1"], row["threshold"])), sweep
