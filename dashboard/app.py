"""Credyrix dashboard entry point."""

import streamlit as st

from credyrix.config import PROJECT_ROOT
from dashboard.components.navigation import navigation
from dashboard.services.data_provider import MODES, settings

st.set_page_config(
    page_title="Credyrix | Financial Intelligence",
    page_icon=":material/monitoring:",
    layout="wide",
)
st.html(PROJECT_ROOT / "dashboard/assets/styles.css")

with st.sidebar:
    st.markdown("## Credyrix")
    st.caption("FINANCIAL INTELLIGENCE WORKSPACE")
    selected_mode = st.radio(
        "Data mode",
        list(MODES),
        format_func=MODES.__getitem__,
        index=list(MODES).index(settings()["default_mode"]),
        key="active_data_mode",
    )
    st.caption("Educational analysis only")
st.session_state["dashboard_mode"] = selected_mode
navigation().run()
