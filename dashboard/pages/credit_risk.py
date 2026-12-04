"""Educational scoring of explicitly invented scenarios."""

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import show
from dashboard.components.kpi_cards import cards, percentage
from dashboard.components.status import educational, heading
from dashboard.services.data_provider import DataUnavailable
from dashboard.services.model_service import (
    SCENARIOS,
    reference,
    scenario,
    score,
    trusted_model,
)


def render():
    heading(
        "Frozen model / educational scoring",
        "Credit risk demo",
        "Compare approved invented histories using the verified Phase 4 estimator.",
    )
    educational()
    try:
        with st.spinner("Checking the frozen model fingerprint..."):
            approved = reference()
            artifact = trusted_model()
    except DataUnavailable as error:
        st.warning(str(error))
        st.caption(
            "The Model performance page remains available from aggregate evidence."
        )
        return
    st.caption(
        f"Model E05 | Credyrix v0.5.0 | Feature Set {approved['feature_set']} | "
        f"SHA-256 {approved['model_sha256'][:12]}... | Native probability"
    )
    with st.form("risk_demo"):
        example = st.selectbox("Invented scenario", SCENARIOS)
        limit = st.number_input(
            "Demonstration credit limit (NTD)",
            min_value=10_000,
            max_value=1_000_000,
            value=120_000,
            step=10_000,
        )
        submitted = st.form_submit_button("Estimate probability")
    st.caption(
        "The model expects the credit limit plus six months of signed bills, recorded payments and status codes. "
        "The examples provide all 19 inputs. Do not enter real borrower details."
    )
    if not submitted:
        return
    try:
        result = score(artifact, scenario(example, limit))
    except (ValueError, TypeError):
        st.error("The example inputs did not satisfy the frozen financial schema.")
        return
    above = result["probability"] >= result["threshold"]
    cards(
        (
            "Estimated next-month default",
            percentage(result["probability"]),
            "Historical UCI model estimate.",
        ),
        (
            "Frozen demo threshold",
            percentage(result["threshold"]),
            "Selected using Phase 4 validation F1.",
        ),
        (
            "Threshold comparison",
            "At or above" if above else "Below",
            "Educational risk-flag comparison only.",
        ),
    )
    table = pd.DataFrame(result["contributions"]).sort_values("Contribution")
    table["Direction"] = table.Contribution.map(
        lambda value: "Raises raw score" if value > 0 else "Lowers raw score"
    )
    show(
        px.bar(
            table,
            y="Feature",
            x="Contribution",
            color="Direction",
            orientation="h",
            color_discrete_map={
                "Raises raw score": "#B95C35",
                "Lowers raw score": "#8C414C",
            },
            labels={"Contribution": result["units"]},
            title="Local TreeSHAP | strongest signed contributions",
        )
    )
    st.caption(
        "Contributions describe the raw model score, not interventions. No individual uncertainty band is validated. "
        "These estimates do not apply to contemporary Indonesian borrowers."
    )


if __name__ == "__main__":
    render()
