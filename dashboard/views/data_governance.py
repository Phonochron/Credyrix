"""Source, quality and redacted run metadata."""

import pandas as pd
import streamlit as st

from dashboard.components.kpi_cards import cards, number
from dashboard.components.status import heading, source
from dashboard.services.data_provider import settings, verified_json


def render():
    heading(
        "Source and quality",
        "Data governance",
        "See where the data came from, what was loaded, and whether any records were missing or rejected.",
    )
    data = source()
    p = data["portfolio"]
    cards(
        (
            "Missing default outcomes",
            number(p["missing_labels"]),
            "Clients without a recorded next-month default outcome.",
        ),
        (
            "Complete status histories",
            number(p["complete_status_histories"]),
            "UCI clients with six observed status codes.",
        ),
        (
            "Source files",
            "Verified",
            "The source record matches the approved data files.",
        ),
    )
    st.info(
        "Credyrix uses historical UCI credit card data and a separate simulated loan dataset."
    )
    with st.expander("Check this deployment"):
        st.caption(
            "Run an on-demand check of the database connection and two fictional model examples. "
            "No connection details or credentials are displayed."
        )
        if st.button("Run deployment checks"):
            from dashboard.services.data_provider import DataUnavailable
            from dashboard.services.hosted_verification import verify_hosted

            try:
                with st.spinner("Checking the connection and model..."):
                    check = verify_hosted()
            except (DataUnavailable, ValueError, TypeError):
                st.error(
                    "The deployment check could not finish. Check connected data and model access."
                )
            else:
                database_ok = (
                    check["runtime_role"]
                    and check["can_read"]
                    and not check["can_write"]
                    and check["tls"]
                )
                st.write(f"Python: {check['python']}")
                st.write(
                    f"Checkout commit: {check['checkout_commit'] or 'Unavailable'}"
                )
                st.write(
                    f"Runtime role, TLS and client-table permissions: {'Passed' if database_ok else 'Needs attention'}"
                )
                st.write(
                    f"Database check: {check['database_ms']} ms (one connection; not a page-load benchmark)"
                )
                st.write(
                    f"Model examples: {check['probabilities'][0]:.10f}, {check['probabilities'][1]:.10f}"
                )
                st.write(
                    f"Model reference comparison: {'Passed' if check['model_matches'] else 'Needs attention'}"
                )
    st.subheader("Source and file verification")
    st.code(data["latest"]["manifest_sha256"], language=None)
    st.caption(f"Last successful data import: {data['latest']['snapshot_utc']} UTC")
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
    st.subheader("Recent data imports")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Completed UTC": row["ended_utc"],
                    "Status": row["status"],
                    "Rejected rows": row["rejected_rows"],
                    "Source rows": sum(row["source_counts"].values()),
                    "Loaded rows": sum(row["loaded_counts"].values()),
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
