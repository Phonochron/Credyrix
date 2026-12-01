"""Stable page-local filter controls and reset behavior."""

import streamlit as st

BEHAVIOR = (
    "All histories",
    "Zero positive months",
    "One positive month",
    "Two or more positive months",
    "Incomplete history",
)
SYNTHETIC_SCOPES = (
    "All loans",
    "Loans with overdue schedules",
    "Loans without overdue schedules",
)


def reset(*keys, label="Reset filters"):
    def clear():
        for key in keys:
            st.session_state.pop(key, None)

    st.button(label, on_click=clear, key=f"reset_{keys[0]}")


def portfolio_filters(bounds, live):
    dimensions = {
        "Repayment behavior": "positive_months",
        "Credit limit band": "credit_limit_ntd",
    }
    dimension = st.selectbox("Segment dimension", dimensions, key="portfolio_dimension")
    if not live:
        st.caption(
            "Credit-limit and repayment-history filters require PostgreSQL. Segment summaries remain available."
        )
        reset("portfolio_dimension")
        return dimensions[dimension], None, BEHAVIOR[0]
    a, b = st.columns(2)
    with a:
        limits = st.slider(
            "Credit limit (NTD)", *bounds, value=tuple(bounds), key="portfolio_limits"
        )
    with b:
        behavior = st.selectbox("Repayment history", BEHAVIOR, key="portfolio_behavior")
    reset("portfolio_dimension", "portfolio_limits", "portfolio_behavior")
    return dimensions[dimension], limits, behavior


def payment_filter(months):
    span = st.select_slider(
        "Observation period",
        options=months,
        value=(months[0], months[-1]),
        format_func=lambda value: value[:7],
        key="payment_period",
    )
    reset("payment_period")
    return span


def lending_filter(live):
    if not live:
        st.caption(
            "Loan-status filtering requires PostgreSQL. The verified snapshot covers all synthetic loans."
        )
        return SYNTHETIC_SCOPES[0]
    scope = st.selectbox("Loan scope", SYNTHETIC_SCOPES, key="loan_scope")
    reset("loan_scope")
    return scope
