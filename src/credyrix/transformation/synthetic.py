"""Generate original synthetic loan schedules using integer demo cents."""

from datetime import date, timedelta
from random import Random

import pandas as pd


def generate(seed, size=120):
    rng = Random(seed)
    loans, schedule, payments = [], [], []
    for loan in range(1, size + 1):
        originated = date(2024, 1, 1) + timedelta(days=rng.randrange(120))
        principal = rng.randrange(15_000, 180_001)
        installments = rng.randrange(3, 7)
        share, remainder = divmod(principal, installments)
        loans.append((loan, originated, principal, installments))
        for number in range(1, installments + 1):
            due = originated + timedelta(days=30 * number)
            amount = share + int(number <= remainder)
            schedule.append((loan, number, due, amount))
            if rng.randrange(5):
                paid_on = due + timedelta(days=rng.randrange(-5, 16))
                payments.append((loan, number, paid_on, amount))
    frames = (
        pd.DataFrame(
            loans, columns=["loan_id", "originated", "principal_cents", "installments"]
        ),
        pd.DataFrame(schedule, columns=["loan_id", "number", "due", "due_cents"]),
        pd.DataFrame(payments, columns=["loan_id", "number", "paid_on", "paid_cents"]),
    )
    validate(*frames)
    return tuple(frame.assign(dataset_origin="original_synthetic") for frame in frames)


def validate(loans, schedule, payments):
    key = ["loan_id", "number"]
    if (
        loans.loan_id.duplicated().any()
        or schedule.duplicated(key).any()
        or payments.duplicated(key).any()
    ):
        raise ValueError("Duplicate synthetic primary key")
    due = schedule.merge(
        loans, on="loan_id", how="left", validate="many_to_one", indicator=True
    )
    paid = payments.merge(
        due.drop(columns="_merge"),
        on=key,
        how="left",
        validate="one_to_one",
        indicator=True,
    )
    totals = schedule.groupby("loan_id").due_cents.agg(["size", "sum"])
    expected = loans.set_index("loan_id")[["installments", "principal_cents"]]
    if (
        not due._merge.eq("both").all()
        or not paid._merge.eq("both").all()
        or not pd.to_datetime(due.due)
        .eq(pd.to_datetime(due.originated) + pd.to_timedelta(30 * due.number, unit="D"))
        .all()
        or not due.number.between(1, due.installments).all()
        or due.due_cents.le(0).any()
        or paid.paid_on.lt(paid.originated).any()
        or not paid.paid_cents.eq(paid.due_cents).all()
        or not totals.reindex(expected.index)
        .set_axis(expected.columns, axis=1)
        .equals(expected)
    ):
        raise ValueError(
            "Inconsistent synthetic keys, dates, amounts or row accounting"
        )
