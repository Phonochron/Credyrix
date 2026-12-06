"""Named navigation for the approved dashboard pages."""

import streamlit as st

from dashboard.views.overview import render as render_overview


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
                "views/portfolio.py",
                title="Credit card portfolio",
                icon=":material/pie_chart:",
            ),
            st.Page(
                "views/payments.py",
                title="Payment trends",
                icon=":material/calendar_month:",
            ),
            st.Page(
                "views/business_insights.py",
                title="Business insights",
                icon=":material/lightbulb:",
            ),
        ],
        "Loans and risk": [
            st.Page(
                "views/lending_operations.py",
                title="Loan simulation",
                icon=":material/account_balance:",
            ),
            st.Page(
                "views/credit_risk.py",
                title="Credit risk demo",
                icon=":material/analytics:",
            ),
            st.Page(
                "views/model_performance.py",
                title="Model performance",
                icon=":material/monitoring:",
            ),
        ],
        "Reports and data quality": [
            st.Page(
                "views/reporting_center.py",
                title="Reporting center",
                icon=":material/summarize:",
            ),
            st.Page(
                "views/data_governance.py",
                title="Data governance",
                icon=":material/shield:",
            ),
        ],
    }
    selected = st.navigation(groups, position="hidden")
    with st.sidebar:
        for index, (label, pages) in enumerate(groups.items()):
            with st.container(border=True, key=f"cred_navigation_group_{index}"):
                st.caption(label.upper())
                for page in pages:
                    st.page_link(page, width="stretch")
    return selected
