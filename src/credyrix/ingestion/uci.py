"""Load the UCI workbook-equivalent CSV with its own credit card schema."""

import pandas as pd

from credyrix.ingestion.source import inventory

SOURCE_COLUMNS = ["ID", *(f"X{i}" for i in range(1, 24)), "Y"]
MONTHS = ("2005-09", "2005-08", "2005-07", "2005-06", "2005-05", "2005-04")
COLUMNS = [
    "client_id",
    "credit_limit_ntd",
    "sex_code",
    "education_code",
    "marriage_code",
    "age_years",
    *(f"repayment_status_{month}" for month in MONTHS),
    *(f"bill_ntd_{month}" for month in MONTHS),
    *(f"paid_ntd_{month}" for month in MONTHS),
    "default_payment_next_month",
]


def normalize(frame):
    if list(frame.columns) != SOURCE_COLUMNS:
        raise ValueError("Unexpected UCI columns or column order")
    if (
        frame.empty
        or frame.isna().any().any()
        or not all(pd.api.types.is_integer_dtype(dtype) for dtype in frame.dtypes)
    ):
        raise ValueError("UCI source requires nonempty integer fields")
    if frame.ID.duplicated().any() or frame.ID.le(0).any():
        raise ValueError("UCI client IDs must be positive and unique")
    if not frame.Y.isin([0, 1]).all():
        raise ValueError("UCI target must be binary")
    result = frame.set_axis(COLUMNS, axis=1)
    status = result.filter(like="repayment_status_")
    if (
        result.credit_limit_ntd.le(0).any()
        or result.age_years.le(0).any()
        or result.filter(like="paid_ntd_").lt(0).any().any()
        or not status.isin(range(-2, 10)).all().all()
    ):
        raise ValueError("Invalid UCI credit, age, payment or status values")
    return result


def load(root, profile):
    source = root / profile["input"]
    if inventory(source)["sha256"] != profile["sha256"]:
        raise ValueError("UCI source checksum mismatch")
    result = normalize(pd.read_csv(source))
    if len(result) != profile["rows"]:
        raise ValueError("UCI source row count mismatch")
    return result


def monthly_history(clients):
    monthly = pd.concat(
        [
            clients[
                [
                    "client_id",
                    f"repayment_status_{month}",
                    f"bill_ntd_{month}",
                    f"paid_ntd_{month}",
                ]
            ]
            .set_axis(
                ["client_id", "repayment_status_code", "bill_ntd", "paid_ntd"], axis=1
            )
            .assign(month=month)
            for month in MONTHS
        ],
        ignore_index=True,
    )
    if (
        len(monthly) != len(clients) * len(MONTHS)
        or monthly.duplicated(["client_id", "month"]).any()
        or not monthly.client_id.isin(clients.client_id).all()
    ):
        raise ValueError("UCI monthly history failed relational validation")
    return monthly
