"""Named navigation for the approved dashboard pages."""

import streamlit as st

from dashboard.pages.overview import render as render_overview


def overview():
    render_overview(show_shortcuts=True)


def navigation():
    groups = {
        "Explore the data": [
            st.Page(
                overview,
                title="Executive overview",
                icon=":material/space_dashboard:",
                default=True,
            ),
            st.Page(
                "pages/portfolio.py",
                title="Credit card portfolio",
                icon=":material/pie_chart:",
            ),
            st.Page(
                "pages/payments.py",
                title="Payment trends",
                icon=":material/calendar_month:",
            ),
            st.Page(
                "pages/business_insights.py",
                title="Business insights",
                icon=":material/lightbulb:",
            ),
        ],
        "Loans and risk": [
            st.Page(
                "pages/lending_operations.py",
                title="Loan simulation",
                icon=":material/account_balance:",
            ),
            st.Page(
                "pages/credit_risk.py",
                title="Credit risk demo",
                icon=":material/analytics:",
            ),
            st.Page(
                "pages/model_performance.py",
                title="Model performance",
                icon=":material/monitoring:",
            ),
        ],
        "Reports and data quality": [
            st.Page(
                "pages/reporting_center.py",
                title="Reporting center",
                icon=":material/summarize:",
            ),
            st.Page(
                "pages/data_governance.py",
                title="Data governance",
                icon=":material/shield:",
            ),
        ],
    }
    selected = st.navigation(groups, position="hidden")
    for label, pages in groups.items():
        st.sidebar.caption(label.upper())
        for page in pages:
            st.sidebar.page_link(page, width="stretch")
    return selected
