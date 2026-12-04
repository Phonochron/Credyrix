"""Historical UCI monthly behavior, with period-aware transitions."""

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import PALETTE, lines, show
from dashboard.components.filters import payment_filter
from dashboard.components.kpi_cards import cards, number
from dashboard.components.status import empty, heading, source
from dashboard.services.analytics_service import payment_scope


def render():
    heading(
        "Monthly credit card records",
        "Payment intelligence",
        "Follow the six recorded months of the historical Taiwan sample.",
    )
    data = source()
    months = [row["month"] for row in data["monthly"]]
    begin, end = payment_filter(months)
    monthly, statuses, transitions = payment_scope(data, begin, end)
    trend = pd.DataFrame(monthly).assign(Period=lambda frame: frame.month.str[:7])
    cards(
        (
            "Observations in period",
            number(trend.rows.sum()),
            "Client-months, not unique clients.",
        ),
        (
            "Positive prior bills",
            number(trend.eligible_paid_bill_rows.sum()),
            "Monthly records with a positive bill in the immediately preceding month.",
        ),
        (
            "Contiguous status pairs",
            number(sum(row["pairs"] for row in transitions)),
            "Both months of each pair must be selected.",
        ),
    )
    a, b, c = st.tabs(
        ["Amounts", "Status & transitions", "Utilization & payment proxies"]
    )
    with a:
        amounts = trend.rename(
            columns={
                "bill_ntd_median": "Median bill",
                "paid_ntd_median": "Median payment",
            }
        )
        show(
            lines(
                amounts,
                "Period",
                ["Median bill", "Median payment"],
                "Median statement and paid amounts | selected UCI client-months",
                {"value": "NTD", "variable": "Amount"},
            )
        )
    with b:
        status = pd.DataFrame(statuses).assign(
            Period=lambda frame: frame.month.str[:7],
            Code=lambda frame: frame.repayment_status_code.astype(int).astype(str),
        )
        labels = {
            "-2": "-2 - underspecified",
            "-1": "-1 - paid duly",
            "0": "0 - underspecified",
            "1": "1 - one month",
        }
        status["Status group"] = status.Code.map(labels).fillna("2+ - multiple months")
        grouped = status.groupby(["Period", "Status group"], as_index=False).rows.sum()
        show(
            px.bar(
                grouped,
                x="Period",
                y="rows",
                color="Status group",
                category_orders={
                    "Status group": [*labels.values(), "2+ - multiple months"]
                },
                color_discrete_sequence=PALETTE,
                title="Recorded status distribution | selected UCI client-months",
                labels={"rows": "Client-month rows"},
            )
        )
        with st.expander("Exact counts by recorded status code"):
            st.dataframe(
                status.pivot(index="Period", columns="Code", values="rows")
                .fillna(0)
                .astype(int),
                width="stretch",
            )
        if transitions:
            pairs = pd.DataFrame(transitions)
            matrix = pairs.pivot_table(
                index="prior_contiguous_status",
                columns="repayment_status_code",
                values="pairs",
                aggfunc="sum",
                fill_value=0,
            )
            show(
                px.imshow(
                    matrix,
                    x=[str(int(code)) for code in matrix.columns],
                    y=[str(int(code)) for code in matrix.index],
                    aspect="auto",
                    color_continuous_scale="Oranges",
                    title="Contiguous repayment transitions | counts",
                    labels={
                        "x": "Current-month code",
                        "y": "Previous-month code",
                        "color": "Pairs",
                    },
                )
            )
            with st.expander("Exact transition counts"):
                st.dataframe(matrix.astype(int), width="stretch")
        else:
            empty("Select at least two adjacent months to view transitions.")
        st.caption(
            f"Full April–September cohort: {number(data['portfolio']['repeated_positive_clients'])} "
            "clients had at least two positive statuses. Codes −2 and 0 are kept as underspecified."
        )
    with c:
        metrics = (
            ("positive_status_share", "Positive-code share"),
            ("utilization_proxy_median", "Typical bill relative to credit limit"),
            ("paid_to_prior_bill_proxy_median", "Median paid / prior positive bill"),
        )
        for column, title in metrics:
            figure = lines(
                trend,
                "Period",
                column,
                f"{title} | selected UCI client-months",
                {column: "Ratio"},
            )
            figure.update_yaxes(tickformat=".0%")
            show(figure)
        st.caption(
            "The payment ratio compares paid in month t with the preceding positive statement. "
            "It does not establish settlement. April has no previous observed period."
        )


if __name__ == "__main__":
    render()
