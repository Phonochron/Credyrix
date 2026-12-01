"""Synthetic schedule-level allocation against an explicit cutoff."""

from datetime import date

import pandas as pd

from credyrix.analytics.portfolio import ratio

AS_OF = date(2024, 9, 30)
KEY = ["loan_id", "number"]


def lending_metrics(loans, schedules, payments, as_of=AS_OF):
    if loans.loan_id.duplicated().any() or schedules.duplicated(KEY).any():
        raise ValueError("Synthetic loan or schedule grain is not unique")
    origins = loans.set_index("loan_id").originated
    schedule_keys = pd.MultiIndex.from_frame(schedules[KEY])
    payment_keys = pd.MultiIndex.from_frame(payments[KEY])
    loan_dates = schedules.loan_id.map(origins)
    if (
        loan_dates.isna().any()
        or not payment_keys.isin(schedule_keys).all()
        or schedules.due.lt(loan_dates).any()
        or payments.paid_on.lt(payments.loan_id.map(origins)).any()
        or schedules.due_cents.le(0).any()
        or payments.paid_cents.le(0).any()
    ):
        raise ValueError("Invalid synthetic schedule, date or payment allocation")
    eligible = loans.loc[loans.originated.le(as_of), "loan_id"]
    schedule = schedules.loc[schedules.loan_id.isin(eligible)].copy()
    paid = payments.loc[payments.paid_on.le(as_of) & payments.loan_id.isin(eligible)]
    allocated = paid.merge(schedule[KEY + ["due"]], on=KEY, validate="many_to_one")
    observed = allocated.groupby(KEY).paid_cents.sum()
    timely = (
        allocated.loc[allocated.paid_on.le(allocated.due)].groupby(KEY).paid_cents.sum()
    )
    schedule = schedule.join(observed.rename("paid"), on=KEY).join(
        timely.rename("timely"), on=KEY
    )
    for col in ("paid", "timely"):
        schedule[col] = schedule[col].fillna(0).astype("int64")
    schedule["credited"] = schedule[["paid", "due_cents"]].min(axis=1)
    schedule["uncovered"] = schedule.due_cents - schedule.credited
    due = schedule.loc[schedule.due.le(as_of)]
    future = schedule.loc[schedule.due.gt(as_of)]
    overdue = due.loc[due.due.lt(as_of) & due.uncovered.gt(0)]
    dpd = (pd.Timestamp(as_of) - pd.to_datetime(overdue.due)).dt.days
    total_due = int(due.due_cents.sum())
    credited = int(due.credited.sum())
    on_time = int(due.timely.ge(due.due_cents).sum())
    gross = int(paid.paid_cents.sum())
    future_credited = int(future.credited.sum())
    excess = int((schedule.paid - schedule.credited).sum())
    if gross != credited + future_credited + excess:
        raise ValueError("Synthetic cash does not reconcile")
    return {
        "profile": "original_synthetic",
        "as_of": as_of.isoformat(),
        "loans": len(eligible),
        "due_schedules": len(due),
        "future_schedules": len(future),
        "due_cents": total_due,
        "gross_collected_cents": gross,
        "credited_due_cents": credited,
        "credited_future_cents": future_credited,
        "excess_cents": excess,
        "collection_rate": ratio(credited, total_due),
        "on_time_schedules": on_time,
        "on_time_rate": ratio(on_time, len(due)),
        "overdue_schedules": len(overdue),
        "overdue_remaining_due_cents": int(overdue.uncovered.sum()),
        "median_days_past_due": float(dpd.median()) if len(dpd) else None,
        "max_days_past_due": int(dpd.max()) if len(dpd) else None,
    }


def read_lending(connection):
    return tuple(
        pd.read_sql_query(f"SELECT * FROM core.{table} ORDER BY {keys}", connection)
        for table, keys in (
            ("synthetic_loans", "loan_id"),
            ("synthetic_schedules", "loan_id, number"),
            ("synthetic_payments", "loan_id, number"),
        )
    )
