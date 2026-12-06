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
    loading = (
        "Connecting to the database and checking the latest data..."
        if mode() == "postgresql"
        else "Opening the verified saved data..."
    )
    with st.spinner(loading):
        try:
            data = load(mode())
        except DataUnavailable as error:
            st.error(str(error))
            st.caption(
                "Check your connection and try again, or choose Saved data in the sidebar."
            )
            st.stop()
    if mode() == "snapshot":
        st.caption(f"Source: {MODES[mode()]} · Data saved on {data['snapshot_date']}")
    else:
        st.caption(
            f"Source: {MODES[mode()]} · Last data import: {data['latest']['snapshot_utc']} UTC"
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
