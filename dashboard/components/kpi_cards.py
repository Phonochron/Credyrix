"""Consistent formatted KPI cards."""

import streamlit as st


def percentage(value):
    return f"{value:.2%}" if value is not None else "Not available"


def number(value):
    return f"{value:,.0f}" if value is not None else "Not available"


def cards(*metrics):
    for column, (label, value, detail) in zip(
        st.columns(len(metrics)), metrics, strict=True
    ):
        with column:
            st.metric(label, value, border=True, help=detail)
