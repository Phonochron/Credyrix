"""Page framing and public-safe provider states."""

import html

import streamlit as st

from dashboard.services.data_provider import MODES, DataUnavailable, load, settings


def heading(section, title, description):
    with st.container(key=f"cred_page_header_{title.lower().replace(' ', '_')}"):
        st.html(f'<p class="cred-kicker">{html.escape(section)}</p>')
        st.title(title)
        st.write(description)


def mode():
    return st.session_state.get("dashboard_mode", settings()["default_mode"])


def source():
    with st.spinner("Checking dataset evidence..."):
        try:
            data = load(mode())
        except DataUnavailable as error:
            st.error(str(error))
            st.caption(
                "Change the data mode explicitly in the sidebar or check the local setup guide."
            )
            st.stop()
    if mode() == "snapshot":
        st.caption(
            f"Data mode · {MODES[mode()]} | Evidence {data['version']} | Snapshot {data['snapshot_date']}"
        )
    else:
        st.caption(
            f"Data mode · {MODES[mode()]} | Last committed ETL {data['latest']['snapshot_utc']} UTC"
        )
    return data


def educational():
    st.info(
        "Educational demonstration. Scores and thresholds must not be used for credit approval or rejection."
    )


def empty(
    message="No records match this scope. Reset filters to see the available population.",
):
    st.info(message)
