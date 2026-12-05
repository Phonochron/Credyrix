"""Credyrix dashboard entry point."""

import sys
from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

# A runtime-only install has dependencies but no editable Credyrix package.
checkout = Path(__file__).resolve().parents[1]
for import_root in (checkout, checkout / "src"):
    path = str(import_root)
    if path in sys.path:
        sys.path.remove(path)
    sys.path.insert(0, path)

from credyrix.config import PROJECT_ROOT
from credyrix.database.connection import database_url
from dashboard.components.navigation import navigation
from dashboard.services.data_provider import MODES, settings

st.set_page_config(
    page_title="Credyrix | Financial Intelligence",
    page_icon=":material/monitoring:",
    layout="wide",
)

try:
    st.secrets.to_dict()
except StreamlitSecretNotFoundError:
    pass

st.html(PROJECT_ROOT / "dashboard/assets/styles.css")

with st.sidebar:
    st.html(
        '<div class="cred-brand"><span aria-hidden="true">C</span>'
        "<div><strong>Credyrix</strong><small>Lending intelligence</small></div></div>"
    )
    st.markdown("#### Data source")
    try:
        database_url()
    except ValueError as error:
        modes = ["snapshot"]
        if str(error).startswith("Set "):
            st.caption("Connected data needs a database URL in the app secrets.")
        else:
            st.caption("The database URL in the app secrets has an invalid format.")
    else:
        modes = list(MODES)
    selected_mode = st.radio(
        "Choose a data source",
        modes,
        format_func=MODES.__getitem__,
        index=modes.index(settings()["default_mode"]) if len(modes) > 1 else 0,
        key="active_data_mode",
        help="Saved data opens a verified summary quickly. Connected data reads from the database and offers more filters.",
    )
    st.caption("Educational analysis only")
st.session_state["dashboard_mode"] = selected_mode
navigation().run()
