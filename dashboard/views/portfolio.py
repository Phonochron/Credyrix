"""Portfolio denominators, distributions and segmentation."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.charts import PALETTE, show
from dashboard.components.filters import BEHAVIOR, portfolio_filters
from dashboard.components.kpi_cards import cards, number, percentage
from dashboard.components.status import empty, heading, mode, source
from dashboard.services.data_provider import (
    DataUnavailable,
    database_revision,
    filtered_portfolio,
)


def render():
    heading(
        "Historical credit card data",
        "UCI portfolio",
        "Compare observed outcomes across financial and repayment segments.",
    )
    data = source()
    live = mode() == "postgresql"
    dimension, limits, behavior = portfolio_filters(data["bounds"], live)
    p = data["portfolio"]
    result = {
        "clients": p["clients"],
        "labeled": p["labeled_clients"],
        "default_share": p["observed_default_share"],
        "segments": data["segments"],
    }
    if live and (list(limits) != data["bounds"] or behavior != BEHAVIOR[0]):
        try:
            with st.spinner("Recalculating selected client scope..."):
                result = filtered_portfolio(database_revision(), *limits, behavior)
        except DataUnavailable as error:
            st.error(str(error))
            st.stop()
    cards(
        (
            "Clients in scope",
            number(result["clients"]),
            "Unique clients matching the selected filters.",
        ),
        (
            "Labeled in scope",
            number(result["labeled"]),
            "Clients with observed outcome.",
        ),
        (
            "Observed default",
            percentage(result["default_share"]),
            "Observed defaults divided by labels in scope.",
        ),
    )
    st.caption(
        f"Active client scope: {behavior}. Segment shares are relative to the selected population."
    )
    if not result["clients"]:
        empty()
        return
    table = pd.DataFrame(
        [row for row in result["segments"] if row["dimension"] == dimension]
    )
    chart = table.dropna(subset=["observed_default_share"])
    if not chart.empty:
        figure = go.Figure(
            go.Bar(
                x=chart.segment,
                y=chart.observed_default_share,
                marker_color=PALETTE[0],
                error_y={
                    "type": "data",
                    "array": chart.ci_high - chart.observed_default_share,
                    "arrayminus": chart.observed_default_share - chart.ci_low,
                },
                customdata=chart[["clients", "labeled_clients"]],
                hovertemplate="%{x}<br>Observed outcome %{y:.2%}<br>Clients %{customdata[0]:,}<br>Labeled %{customdata[1]:,}<extra></extra>",
            )
        )
        figure.update_layout(
            title="Recorded default rate by group (95% confidence interval)",
            xaxis_title="Segment",
            yaxis_title="Observed default share",
        )
        figure.update_yaxes(tickformat=".0%")
        show(figure)
    st.dataframe(
        table[
            [
                "segment",
                "clients",
                "population_share",
                "observed_default_share",
                "median_limit_ntd",
                "median_mean_utilization_proxy",
            ]
        ].rename(
            columns={
                "segment": "Segment",
                "clients": "Clients",
                "population_share": "Population share",
                "observed_default_share": "Observed default",
                "median_limit_ntd": "Median limit (NTD)",
                "median_mean_utilization_proxy": "Typical estimated credit usage",
            }
        ),
        hide_index=True,
        width="stretch",
        column_config={
            name: st.column_config.NumberColumn(name, format="percent")
            for name in (
                "Population share",
                "Observed default",
                "Typical estimated credit usage",
            )
        },
    )
    credit = p["credit_limit_ntd"]
    st.caption(
        f"Full snapshot limit distribution (independent of filters): P25 {number(credit['p25'])} | "
        f"median {number(credit['median'])} | P75 {number(credit['p75'])} NTD."
    )
    st.caption(
        "Utilization is mean signed statement divided by credit limit, not a live balance."
    )


if __name__ == "__main__":
    render()
