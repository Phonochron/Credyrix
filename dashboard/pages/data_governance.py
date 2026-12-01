"""Source, quality and redacted run metadata."""

import pandas as pd
import streamlit as st

from dashboard.components.kpi_cards import cards, number
from dashboard.components.status import heading, source
from dashboard.services.data_provider import settings, verified_json


def render():
    heading(
        "Evidence and provenance",
        "Data governance",
        "Verify dataset scope, approved inputs, row accounting and the ETL evidence behind this view.",
    )
    data = source()
    p = data["portfolio"]
    cards(
        (
            "Missing labels",
            number(p["missing_labels"]),
            "Client-level missing UCI outcome labels.",
        ),
        (
            "Complete status histories",
            number(p["complete_status_histories"]),
            "UCI clients with six observed status codes.",
        ),
        (
            "Manifest status",
            "Verified",
            "Matches the approved source manifest for this provider.",
        ),
    )
    st.info(
        "The workspace uses uci_public_demo and a separately generated original_synthetic example. Home Credit remains suspended."
    )
    st.subheader("Manifest and attribution")
    st.code(data["latest"]["manifest_sha256"], language=None)
    st.caption(
        f"Latest successful ETL recorded in this evidence: {data['latest']['snapshot_utc']} UTC"
    )
    st.markdown(
        "I-Cheng Yeh, *Default of Credit Card Clients* (2009). "
        "[UCI repository](https://doi.org/10.24432/C55S3H) · "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
        "Credyrix transformed and aggregated the approved data."
    )
    manifest = verified_json(settings()["source_manifest"])
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Table": name,
                    "Profile": table["origin"],
                    "Rows": table["rows"],
                    "File SHA-256": table["sha256"],
                }
                for name, table in manifest["tables"].items()
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    st.subheader("Recent ETL records")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Completed UTC": row["ended_utc"],
                    "Status": row["status"],
                    "Rejected rows": row["rejected_rows"],
                    "Source rows": sum(row["source_counts"].values()),
                    "Core rows": sum(row["loaded_counts"].values()),
                    "Elapsed ms": row["duration_ms"],
                }
                for row in data["audit"]
            ]
        ),
        width="stretch",
        hide_index=True,
    )
    if data["audit"]:
        committed = next(
            (row for row in data["audit"] if row["status"] == "committed"), None
        )
        if committed:
            names = sorted(
                set(committed["loaded_counts"]) | set(committed["source_counts"])
            )
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Table": name,
                            "Source rows": committed["source_counts"].get(name),
                            "Loaded rows": committed["loaded_counts"].get(name),
                        }
                        for name in names
                    ]
                ),
                width="stretch",
                hide_index=True,
            )
    st.caption(
        f"Missing monthly fields: {p['missing_monthly_values']}. The UCI outcome is historical, the model test is internal, "
        "and no row-level identifiers or connection settings are shown."
    )


if __name__ == "__main__":
    render()
