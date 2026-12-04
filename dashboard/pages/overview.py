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
    st.info(
        "Start with the historical credit card data to explore payment patterns. "
        "Try the fictional loan and risk examples, then create a report to save the results."
    )
    data = source()
    p = data["portfolio"]
    cards(
        (
            "Clients with a known outcome",
            number(p["labeled_clients"]),
            "Clients whose next-month default status is recorded.",
        ),
        (
            "Recorded default rate",
            percentage(p["observed_default_share"]),
            "Share of clients with a known outcome who defaulted the next month.",
        ),
        (
            "Monthly observations",
            number(p["monthly_rows"]),
            "One record per client per month, April to September 2005.",
        ),
        (
            "Median credit limit",
            f"{number(p['credit_limit_ntd']['median'])} NTD",
            "Median over UCI clients.",
        ),
    )
    if show_shortcuts:
        with st.container(border=True):
            st.subheader("Explore the dashboard")
            data_step, analysis_step, report_step = st.columns(3)
            with data_step:
                st.write("**Check the source**")
                st.page_link("pages/data_governance.py", label="Review data quality")
            with analysis_step:
                st.write("**Explore findings**")
                st.page_link("pages/portfolio.py", label="Explore credit card data")
                st.page_link("pages/payments.py", label="See payment trends")
                st.page_link("pages/business_insights.py", label="Read key findings")
            with report_step:
                st.write("**Test and share**")
                st.page_link(
                    "pages/lending_operations.py", label="Explore simulated loans"
                )
                st.page_link("pages/credit_risk.py", label="Try the credit risk demo")
                st.page_link("pages/model_performance.py", label="Review model results")
                st.page_link("pages/reporting_center.py", label="Create a report")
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
                "Average precision on test data",
                f"{model['test']['average_precision']:.4f}",
            )
            st.caption(
                f"Simple baseline average precision {model['dummy']['average_precision']:.4f} | {model['splits']['test']['rows']:,} test clients"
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
