"""Present approved findings in plain language."""

import streamlit as st

from dashboard.components.status import heading, source

DATASETS = {
    "uci_public_demo": "Historical credit card data (UCI)",
    "original_synthetic": "Simulated loan data",
}

TITLES = {
    "I01": "How many clients defaulted the next month?",
    "I02": "What credit limits were typical?",
    "I03": "How did recorded late payments change over time?",
    "I04": "How many clients had late payments in at least two months?",
    "I05": "How many records support a comparison with the previous bill?",
    "I06": "Did next-month default rates differ between payment groups?",
    "I07": "How much of the amount due was collected?",
    "I08": "What was still overdue on the reporting date?",
}


def render():
    heading(
        "Key findings",
        "Business insights",
        "Explore findings from historical credit card records or a separate loan simulation.",
    )
    data = source()
    profile = st.selectbox(
        "Choose a dataset", tuple(DATASETS), format_func=DATASETS.__getitem__
    )
    st.caption(
        "Credit card findings describe historical records. Simulated loan findings use a separate fictional dataset."
    )
    for item in (row for row in data["insights"] if row["profile"] == profile):
        with st.container(border=True):
            st.subheader(TITLES.get(item["id"], item["question"]))
            finding = item["finding"].replace("95% CI", "95% confidence interval")
            finding = finding.replace("maximum DPD", "longest delay:")
            finding = finding.replace(" pp ", " percentage points ")
            st.write(finding)
            if profile == "uci_public_demo":
                st.caption(
                    "These historical results describe this dataset and do not establish cause and effect."
                )
            else:
                st.caption("These results describe simulated loans.")
            with st.expander("How this was measured"):
                st.write(f"**Records included:** {item['population']}")
                st.write(f"**Method:** {item['method']}")
                st.write(f"**Interpretation:** {item['interpretation']}")
                st.write(f"**What to explore next:** {item['recommendation']}")
                st.write(f"**Limits:** {item['limitations']}")
                st.caption(f"Reference: {item['evidence']}")


if __name__ == "__main__":
    render()
