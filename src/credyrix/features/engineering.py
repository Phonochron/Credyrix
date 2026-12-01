"""Explicit, row-local financial features for the approved history window."""

import numpy as np
import pandas as pd

from credyrix.ingestion.uci import MONTHS

CHRONOLOGICAL = tuple(reversed(MONTHS))
RAW = ["credit_limit_ntd"] + [
    f"{field}_{month}"
    for field in ("repayment_status", "bill_ntd", "paid_ntd")
    for month in MONTHS
]
DERIVED = [
    "positive_status_share",
    "max_positive_delay",
    "consecutive_positive",
    "mean_bill_ntd",
    "max_bill_ntd",
    "bill_sd_ntd",
    "mean_paid_ntd",
    "payment_frequency",
    "mean_utilization_proxy",
    "mean_lagged_paid_bill_proxy",
]
FEATURES = {"A": RAW, "B": RAW + DERIVED}


def validate_raw(frame):
    if (
        frame.empty
        or frame.columns.duplicated().any()
        or set(frame.columns) != set(RAW)
    ):
        raise ValueError("Expected exactly the 19 approved financial input columns")
    if not all(
        pd.api.types.is_numeric_dtype(dtype) and not pd.api.types.is_bool_dtype(dtype)
        for dtype in frame.dtypes
    ):
        raise ValueError("Financial inputs must be numeric, with NaN allowed")
    if np.isinf(frame.to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Financial inputs must be finite when present")
    if frame.credit_limit_ntd.dropna().le(0).any():
        raise ValueError("Credit limit must be positive when present")
    status = frame.filter(like="repayment_status_").stack().dropna()
    if (
        not status.isin(range(-2, 10)).all()
        or frame.filter(like="paid_ntd_").lt(0).any().any()
    ):
        raise ValueError("Invalid repayment status or negative payment")


def build(frame, feature_set):
    if feature_set not in FEATURES:
        raise ValueError("Feature set must be A or B")
    validate_raw(frame)
    raw = frame.loc[:, RAW].astype(float)
    if feature_set == "A":
        return raw

    def history(field):
        return raw[[f"{field}_{month}" for month in CHRONOLOGICAL]].set_axis(
            CHRONOLOGICAL, axis=1
        )

    status, bills, paid = (
        history(field) for field in ("repayment_status", "bill_ntd", "paid_ntd")
    )
    prior_status = status.shift(axis=1)
    known_pair = status.notna() & prior_status.notna()
    prior_bill = bills.shift(axis=1)
    return raw.assign(
        positive_status_share=status.gt(0).sum(axis=1)
        / status.count(axis=1).replace(0, np.nan),
        max_positive_delay=status.clip(lower=0).max(axis=1),
        consecutive_positive=(status.gt(0) & prior_status.gt(0))
        .any(axis=1)
        .astype(float)
        .where(known_pair.any(axis=1)),
        mean_bill_ntd=bills.mean(axis=1),
        max_bill_ntd=bills.max(axis=1),
        bill_sd_ntd=bills.std(axis=1, ddof=0),
        mean_paid_ntd=paid.mean(axis=1),
        payment_frequency=paid.gt(0).sum(axis=1)
        / paid.count(axis=1).replace(0, np.nan),
        mean_utilization_proxy=bills.div(raw.credit_limit_ntd, axis=0).mean(axis=1),
        mean_lagged_paid_bill_proxy=paid.div(prior_bill.where(prior_bill.gt(0))).mean(
            axis=1
        ),
    )
