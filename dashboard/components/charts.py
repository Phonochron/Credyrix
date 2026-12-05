"""Accessible chart defaults and shared sequence charts."""

from textwrap import wrap

import plotly.express as px
import streamlit as st

PALETTE = ["#B95C35", "#8C414C", "#CF8A32", "#735D4C", "#D46D5D", "#A08565"]


def show(figure):
    title = figure.layout.title.text or ""
    title_lines = wrap(title, width=34, break_long_words=False, break_on_hyphens=False)
    figure.update_layout(
        colorway=PALETTE,
        margin={"l": 16, "r": 20, "t": 40 + 22 * len(title_lines), "b": 35},
        height=400,
        legend={"orientation": "h", "y": -0.32, "title_text": ""},
        title={"text": "<br>".join(title_lines), "x": 0.02, "font_size": 15},
        hoverlabel={"namelength": -1},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        bargap=0.38,
        barcornerradius=4,
    )
    figure.update_xaxes(automargin=True, zeroline=False, showgrid=False)
    figure.update_yaxes(automargin=True, gridcolor="rgba(166,119,83,0.20)")
    with st.container(border=True):
        st.plotly_chart(
            figure,
            width="stretch",
            config={
                "displayModeBar": "hover",
                "displaylogo": False,
                "scrollZoom": False,
            },
        )


def lines(table, x, y, title, labels=None):
    figure = px.line(
        table,
        x=x,
        y=y,
        title=title,
        labels=labels or {},
        markers=True,
        color_discrete_sequence=PALETTE,
    )
    return figure.update_traces(line_width=3, marker_size=7)
