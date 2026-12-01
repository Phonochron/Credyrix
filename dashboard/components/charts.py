"""Accessible chart defaults and shared sequence charts."""

import plotly.express as px
import streamlit as st

PALETTE = ["#12847F", "#4776B4", "#C17A31", "#8757A7", "#726D80", "#C5515C"]


def show(figure):
    figure.update_layout(
        margin={"l": 12, "r": 12, "t": 48, "b": 18},
        height=360,
        legend={"orientation": "h", "y": -0.22},
        hoverlabel={"namelength": -1},
    )
    st.plotly_chart(
        figure, width="stretch", config={"displayModeBar": False, "responsive": True}
    )


def lines(table, x, y, title, labels=None):
    return px.line(
        table,
        x=x,
        y=y,
        title=title,
        labels=labels or {},
        markers=True,
        color_discrete_sequence=PALETTE,
    )
