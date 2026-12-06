"""Preview and download validated aggregate reports."""

import streamlit as st

from credyrix.database.connection import database_url
from credyrix.reporting.templates import REPORTS
from dashboard.components.filters import SYNTHETIC_SCOPES
from dashboard.components.status import educational, heading, mode
from dashboard.services.data_provider import MODES, DataUnavailable, load
from dashboard.services.reporting_service import report_data, report_files

REPORT_LABELS = {
    "executive": "Executive summary",
    "portfolio": "Credit card portfolio",
    "payments": "Payment trends",
    "synthetic": "Simulated loans",
    "model": "Model evaluation",
    "governance": "Data quality and sources",
}


def render():
    heading(
        "Reporting and BI",
        "Reporting center",
        "Preview summary figures and download a report.",
    )
    educational()
    preferred = mode()
    try:
        database_url()
    except ValueError:
        providers = ["snapshot"]
    else:
        providers = list(MODES)
    preferred = preferred if preferred in providers else "snapshot"
    provider = st.selectbox(
        "Data source",
        providers,
        index=providers.index(preferred),
        format_func=MODES.__getitem__,
    )
    if provider == "snapshot":
        st.caption(
            "Choose a payment date range in either source. Select the database for client and loan filters."
        )
    report = st.selectbox(
        "Report type",
        REPORTS,
        format_func=lambda name: REPORT_LABELS.get(name, name.title()),
    )
    output = st.selectbox(
        "File format", ["xlsx", "csv", "json"], format_func=lambda name: name.upper()
    )
    if output == "csv":
        st.caption("CSV tables are packaged together in a ZIP file.")
    scope = {}
    try:
        if report == "payments":
            months = [row["month"][:10] for row in load(provider)["monthly"]]
            scope["months"] = st.select_slider(
                "Observation months", months, (months[0], months[-1])
            )
        if provider == "postgresql" and report == "portfolio":
            low, high = load(provider)["bounds"]
            scope["limits"] = st.slider("Credit limit (NTD)", low, high, (low, high))
        if provider == "postgresql" and report == "synthetic":
            scope["loan_scope"] = st.selectbox("Loan scope", SYNTHETIC_SCOPES)
        tables, metadata = report_data(provider, report, **scope)
    except (DataUnavailable, ValueError) as error:
        st.error(str(error))
        return
    st.caption(
        f"Source: {MODES[provider]} | {metadata['source_version']} | {metadata['population']}"
    )
    st.caption(metadata["attribution"])
    st.subheader("Metric preview")
    first = next(iter(tables.values()))
    st.dataframe(first[:10], hide_index=True, width="stretch")
    st.caption(
        "Report figures passed validation. An optional file lets you verify download integrity."
    )
    request = provider, report, output, scope
    if st.button("Generate report", type="primary"):
        with st.spinner("Preparing report and validating downloads..."):
            st.session_state.pop("report_download", None)
            try:
                st.session_state["report_download"] = (
                    request,
                    report_files(tables, metadata, output),
                )
            except ValueError as error:
                st.error(str(error))
    saved = st.session_state.get("report_download")
    if saved and saved[0] == request:
        files = saved[1]
        artifact = next(name for name in files if name != "manifest.json")
        st.success("Your report is ready to download.")
        st.download_button(
            "Download report", files[artifact], artifact, on_click="ignore"
        )
        st.download_button(
            "Download file verification details",
            files["manifest.json"],
            "manifest.json",
            "application/json",
            on_click="ignore",
        )


if __name__ == "__main__":
    render()
