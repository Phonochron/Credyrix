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
        "Educational example",
        "Credit risk demo",
        "Compare estimated default risk for two fictional payment histories.",
    )
    educational()
    st.write(
        "Choose a fictional payment history and credit limit, then select "
        "**Estimate probability** to see the model's estimate and the factors behind it."
    )
    try:
        with st.spinner("Verifying the model file..."):
            approved = reference()
            artifact = trusted_model()
    except DataUnavailable as error:
        st.warning(str(error))
        st.caption(
            "The Model performance page remains available from aggregate evidence."
        )
        return
    with st.expander("About this model"):
        st.write("This model was tested on historical Taiwanese credit card data.")
        st.caption(
            f"Model E05 | Feature set {approved['feature_set']} | "
            f"SHA-256 {approved['model_sha256'][:12]}..."
        )
    with st.form("risk_demo"):
        example = st.selectbox("Example payment history", SCENARIOS)
        limit = st.number_input(
            "Demonstration credit limit (NTD)",
            min_value=10_000,
            max_value=1_000_000,
            value=120_000,
            step=10_000,
        )
        submitted = st.form_submit_button("Estimate probability", type="primary")
    st.caption(
        "The model expects the credit limit plus six months of signed bills, recorded payments and status codes. "
        "The examples provide all 19 inputs. Do not enter real borrower details."
    )
    if not submitted:
        return
    try:
        with st.spinner("Calculating the estimate and its main factors..."):
            result = score(artifact, scenario(example, limit))
    except (ValueError, TypeError):
        st.error(
            "The model could not use these example inputs. Check the credit limit and try again."
        )
        return
    above = result["probability"] >= result["threshold"]
    st.subheader("Your example result")
    st.write(
        f"For this fictional example, the estimate is {result['probability']:.2%}. "
        f"It is {'at or above' if above else 'below'} the {result['threshold']:.0%} demo cutoff."
    )
    cards(
        (
            "Estimated next-month default",
            percentage(result["probability"]),
            "Historical UCI model estimate.",
        ),
        (
            "Demo cutoff",
            percentage(result["threshold"]),
            "The cutoff used to flag an example for comparison.",
        ),
        (
            "Compared with the demo cutoff",
            "At or above" if above else "Below",
            "Educational risk-flag comparison only.",
        ),
    )
    table = pd.DataFrame(result["contributions"]).sort_values("Contribution")

    def readable_feature(name):
        parts = name.rsplit("_", 1)
        labels = {
            "paid_ntd": "Payment",
            "bill_ntd": "Bill",
            "repayment_status": "Repayment status",
        }
        return (
            f"{labels.get(parts[0], parts[0].replace('_', ' ').title())} · {parts[1]}"
            if len(parts) == 2
            else name.replace("_", " ").title()
        )

    table["Feature"] = table["Feature"].map(readable_feature)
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
            title="Factors that most influenced this model score",
        )
    )
    st.caption(
        "Contributions describe the raw model score, not interventions. No individual uncertainty band is validated. "
        "These estimates do not apply to contemporary Indonesian borrowers."
    )


if __name__ == "__main__":
    render()
