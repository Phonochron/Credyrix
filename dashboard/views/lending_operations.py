"""Cutoff-based metrics for original synthetic schedules only."""

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import PALETTE, show
from dashboard.components.filters import lending_filter
from dashboard.components.kpi_cards import cards, number, percentage
from dashboard.components.status import empty, heading, mode, source
from dashboard.services.data_provider import (
    DataUnavailable,
    database_revision,
    filtered_lending,
)


def render():
    heading(
        "Original synthetic profile",
        "Synthetic lending simulation",
        "Demo-cents accounting for independently generated loans and schedules.",
    )
    data = source()
    scope = lending_filter(mode() == "postgresql")
    result = data["synthetic"]
    if scope != "All loans":
        try:
            with st.spinner("Recalculating synthetic loan scope..."):
                result = filtered_lending(database_revision(), scope)
        except DataUnavailable as error:
            st.error(str(error))
            st.stop()
    st.caption(
        f"Active population: {scope} | fixed observation date {result['as_of']} (inclusive)."
    )
    if not result["loans"]:
        empty()
        return
    cards(
        ("Loans", number(result["loans"]), "Synthetic loans originated by the cutoff."),
        (
            "Recorded payments",
            number(result["recorded_payments"]),
            "Payment records through the cutoff.",
        ),
        (
            "Collection rate",
            percentage(result["collection_rate"]),
            "Credited cents on due schedules / due cents.",
        ),
        (
            "Overdue schedules",
            number(result["overdue_schedules"]),
            "Past-due, underfunded synthetic obligations.",
        ),
    )
    cash = pd.DataFrame(
        {
            "Measure": [
                "Scheduled due",
                "Credited to due",
                "Gross collected",
                "Credited to future",
                "Excess",
            ],
            "Demo cents": [
                result[key]
                for key in (
                    "due_cents",
                    "credited_due_cents",
                    "gross_collected_cents",
                    "credited_future_cents",
                    "excess_cents",
                )
            ],
        }
    )
    show(
        px.bar(
            cash,
            x="Measure",
            y="Demo cents",
            color_discrete_sequence=PALETTE,
            title="Scheduled amounts and recorded allocation | selected synthetic loans",
        )
    )
    cards(
        (
            "Due schedules",
            number(result["due_schedules"]),
            "Obligations due on or before the cutoff.",
        ),
        (
            "On-time fulfillment",
            percentage(result["on_time_rate"]),
            "Fully funded by due date / due schedules.",
        ),
        (
            "Typical days overdue",
            number(result["median_days_past_due"]),
            "Days past due among underfunded, overdue schedules.",
        ),
        (
            "Longest delay in days",
            number(result["max_days_past_due"]),
            "Largest elapsed days among overdue schedules.",
        ),
    )
    st.caption(
        "Allocation matches the schedule key and caps credit at the due amount. Future-due credit and excess remain separate. "
        "No outstanding balance, realized loss or PAR30 is reported."
    )


if __name__ == "__main__":
    render()
