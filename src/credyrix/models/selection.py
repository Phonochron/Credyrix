"""Select from development results using the frozen AP rule."""

COMPLEXITY = {"logistic": 0, "forest": 1, "xgboost": 2}


def select_candidate(results, tolerance):
    eligible = [row for row in results if row["model"] in COMPLEXITY]
    best = max(row["validation"]["average_precision"] for row in eligible)
    return min(
        (
            row
            for row in eligible
            if best - row["validation"]["average_precision"] <= tolerance
        ),
        key=lambda row: (
            COMPLEXITY[row["model"]],
            -row["validation"]["average_precision"],
            row["id"],
        ),
    )
