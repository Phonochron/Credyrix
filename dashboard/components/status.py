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
    with st.spinner(
        "Loading your selected data source. The first database load may take longer."
    ):
        try:
            data = load(mode())
        except DataUnavailable as error:
            st.error(str(error))
            st.caption("Try selecting Saved data in the sidebar.")
            st.stop()
    if mode() == "snapshot":
        st.caption(
            f"Data source · {MODES[mode()]} | Evidence {data['version']} | Snapshot {data['snapshot_date']}"
        )
    else:
        st.caption(
            f"Data source · {MODES[mode()]} | Last successful data import {data['latest']['snapshot_utc']} UTC"
        )
    return data


def educational():
    st.info(
        "Educational demonstration. Scores and thresholds must not be used for credit approval or rejection."
    )


def empty(
    message="No records match these filters. Reset the filters to see more results.",
):
    st.info(message)
