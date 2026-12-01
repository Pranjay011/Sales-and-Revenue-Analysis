"""Reusable UI pieces: cards, headings, themed chart wrapper, KPI cards."""
import plotly.graph_objects as go
import streamlit as st

from .config import FONT_BODY
from .theme import colors, rgba


CARD_ICONS = {"product": "🏆", "category": "🧩", "region": "🌍", "month-over-month": "📈",
              "margin": "💰", "cancelled": "↩️", "completed": "ℹ️"}



def card(name: str):
    """A styled container. The key becomes a CSS class (st-key-card-<name>)."""
    try:
        return st.container(key=f"card-{name}")
    except TypeError:  # very old Streamlit versions do not support container keys
        return st.container()



def style_figure(fig: go.Figure, height: int = 380) -> go.Figure:
    """Apply the active theme to a Plotly figure."""
    PAL, ACCENT, _, _ = colors()
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=PAL["cw"],
        font=dict(family=FONT_BODY, color=PAL["tx"], size=13),
        title=dict(text="", font=dict(size=1)),
        margin=dict(l=10, r=10, t=20, b=10),
        hoverlabel=dict(bgcolor=PAL["sf2"], bordercolor=ACCENT, font=dict(family=FONT_BODY, color=PAL["tx"])),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor=rgba(PAL["bd"], .6), zeroline=False, linecolor=PAL["bd"], tickfont=dict(color=PAL["mu"]))
    fig.update_yaxes(gridcolor=rgba(PAL["bd"], .6), zeroline=False, linecolor=PAL["bd"], tickfont=dict(color=PAL["mu"]))
    return fig



def show_chart(fig: go.Figure, height: int = 380) -> None:
    """Render a themed chart (compatible with different Streamlit versions)."""
    style_figure(fig, height)
    config = {"displayModeBar": False}
    try:
        st.plotly_chart(fig, width="stretch", config=config)
    except TypeError:  # older Streamlit versions
        st.plotly_chart(fig, use_container_width=True, config=config)



def heading(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"<div class='card-title'>{title}</div><div class='card-sub'>{subtitle}</div>",
        unsafe_allow_html=True,
    )


def compact_money(value: float) -> str:
    for limit, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= limit:
            return f"${value / limit:,.2f}{suffix}"
    return f"${value:,.0f}"



def kpi_card(icon, label, value, sub, delay, extra="", tooltip=""):
    return (f"<div class='kpi' style='animation-delay:{delay}ms' title='{tooltip}'>"
            f"<div class='kpi-top'><span class='ico'>{icon}</span><span class='lbl'>{label}</span></div>"
            f"<div class='val'>{value}</div><div class='sub'>{sub}</div>{extra}</div>")
