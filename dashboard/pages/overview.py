"""Executive snapshot for the UCI profile."""

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import PALETTE, show
from dashboard.components.kpi_cards import cards, number, percentage
from dashboard.components.status import educational, heading, source
from dashboard.services.data_provider import DataUnavailable
from dashboard.services.model_service import reference


def render(*, show_shortcuts=False):
    heading(
        "Portfolio briefing",
        "Executive overview",
        "A historical view of Taiwanese credit card behavior, with separate model and simulation evidence.",
    )
    data = source()
    p = data["portfolio"]
    cards(
        (
            "Labeled clients",
            number(p["labeled_clients"]),
            "Unique clients with a recorded UCI outcome.",
        ),
        (
            "Observed default",
            percentage(p["observed_default_share"]),
            "Next-month default label divided by labeled clients.",
        ),
        (
            "Monthly observations",
            number(p["monthly_rows"]),
            "Client-month rows across April to September 2005.",
        ),
        (
            "Median credit limit",
            f"{number(p['credit_limit_ntd']['median'])} NTD",
            "Median over UCI clients.",
        ),
    )
    if show_shortcuts:
        portfolio, payments, risk = st.columns(3)
        portfolio.page_link("pages/portfolio.py", label="Explore portfolio")
        payments.page_link("pages/payments.py", label="Inspect payment trends")
        risk.page_link("pages/credit_risk.py", label="Open credit risk demo")
    left, right = st.columns([3, 2], gap="large")
    with left:
        outcome = pd.DataFrame(
            {
                "Observed label": ["No default", "Default"],
                "Clients": [
                    p["labeled_clients"] - p["observed_defaults"],
                    p["observed_defaults"],
                ],
            }
        )
        show(
            px.bar(
                outcome,
                x="Observed label",
                y="Clients",
                text_auto=",",
                color_discrete_sequence=PALETTE,
                title="Next-month default outcomes",
            )
        )
    with right:
        st.subheader("Model evidence")
        try:
            model = reference()
            st.metric(
                "Internal test average precision",
                f"{model['test']['average_precision']:.4f}",
            )
            st.caption(
                f"Dummy AP {model['dummy']['average_precision']:.4f} | {model['splits']['test']['rows']:,} test clients"
            )
        except DataUnavailable as error:
            st.warning(str(error))
        st.subheader("Business signals")
        for item in [
            row for row in data["insights"] if row["profile"] == "uci_public_demo"
        ][:2]:
            st.write(f"**{item['question']}**  \n{item['finding']}")
    st.caption(
        "Source: I-Cheng Yeh, Default of Credit Card Clients (2009), UCI DOI 10.24432/C55S3H, CC BY 4.0."
    )
    educational()


if __name__ == "__main__":
    render()
