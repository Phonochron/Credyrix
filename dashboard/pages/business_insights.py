"""Display only the approved Phase 3 findings and their scope."""

import streamlit as st

from dashboard.components.status import heading, source


def render():
    heading(
        "Phase 3 evidence",
        "Business insights",
        "Review documented findings with their numerical support and limitations.",
    )
    data = source()
    profile = st.selectbox("Insight profile", ("uci_public_demo", "original_synthetic"))
    for item in (row for row in data["insights"] if row["profile"] == profile):
        with st.expander(
            f"{item['id']} | {item['question']}", expanded=item["id"] in {"I01", "I07"}
        ):
            st.write(item["finding"])
            st.caption(
                f"{item['profile']} | {item['population']} | Evidence {item['evidence']}"
            )
            st.write(f"**Method:** {item['method']}")
            st.write(f"**Interpretation:** {item['interpretation']}")
            st.write(f"**Follow-up:** {item['recommendation']}")
            st.write(f"**Limits:** {item['limitations']}")


if __name__ == "__main__":
    render()
