"""Main page: hero banner, KPI cards, business insights and the explore sections."""
import html
import re

import pandas as pd
import streamlit as st

from . import charts
from .components import CARD_ICONS, card, compact_money, heading, kpi_card, show_chart
from .kpis import (
    average_order_value,
    generate_business_insights,
    monthly_revenue_growth,
    profit_margin,
    total_orders,
    total_profit,
    total_revenue,
    total_sales,
)

SECTIONS = ["📈 Trends", "🏆 Products & Categories", "🌍 Regions & Segments", "💰 Profitability", "📋 Raw Data"]


def render_hero(df: pd.DataFrame, source_type: str) -> None:
    st.markdown(
        "<div class='hero'><div>"
        "<div class='eyebrow'><span class='dot'></span>Sales intelligence</div>"
        "<h1>Sales &amp; Revenue <span class='grad'>Analysis</span></h1>"
        f"<p>{df['OrderID'].nunique():,} orders analysed · source: {html.escape(source_type)}</p>"
        "</div></div>",
        unsafe_allow_html=True,
    )


def render_kpis(df: pd.DataFrame) -> None:
    growth = monthly_revenue_growth(df)
    margin = profit_margin(df)
    growth_chip = (f"<span class='chip {'up' if growth >= 0 else 'down'}'>"
                   f"{'▲' if growth >= 0 else '▼'} {abs(growth):.1f}%</span>")
    meter = f"<div class='meter'><i style='width:{max(0, min(margin, 100)):.0f}%'></i></div>"

    row_one = "".join([
        kpi_card("📦", "Units sold", f"{total_sales(df):,}", "Completed orders only", 0),
        kpi_card("💵", "Revenue", compact_money(total_revenue(df)), "Net of discounts", 70,
                 tooltip=f"${total_revenue(df):,.2f}"),
        kpi_card("🧾", "Orders", f"{total_orders(df):,}", "All order statuses", 140),
        kpi_card("🛒", "Avg. order value", f"${average_order_value(df):,.2f}", "Per completed order", 210),
    ])
    row_two = "".join([
        kpi_card("💰", "Profit", compact_money(total_profit(df)), "After product costs", 280,
                 tooltip=f"${total_profit(df):,.2f}"),
        kpi_card("🎯", "Profit margin", f"{margin:.1f}%", "Share of revenue kept as profit", 350, extra=meter),
        kpi_card("🚀", "Monthly growth", f"{growth:+.1f}%", f"{growth_chip}latest month vs previous", 420),
    ])
    st.markdown(f"<div class='kpi-grid'>{row_one}</div><div class='kpi-grid'>{row_two}</div>",
                unsafe_allow_html=True)


def render_insights(df: pd.DataFrame) -> None:
    st.markdown("<div class='sec-title'>Key insights</div>", unsafe_allow_html=True)
    cards = []
    for i, text in enumerate(generate_business_insights(df)):
        icon = next((e for k, e in CARD_ICONS.items() if k in text.lower()), "💡")
        body = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text))
        cards.append(f"<div class='ins' style='animation-delay:{i * 60}ms'>"
                     f"<div class='e'>{icon}</div><div>{body}</div></div>")
    st.markdown(f"<div class='ins-grid'>{''.join(cards)}</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- sections
def _trends(df: pd.DataFrame) -> None:
    with card("trend"):
        heading("Performance over time", "Pick a metric, then use 3M / 6M / 1Y to zoom in")
        metric = st.radio("Metric", ["Revenue", "Profit", "Orders"], horizontal=True,
                          key="trend_metric", label_visibility="collapsed")
        show_chart(charts.revenue_trend_chart(df, metric), 380)
    with card("orders"):
        heading("Monthly sales volume", "Number of orders per month")
        show_chart(charts.monthly_sales_trend_chart(df), 280)


def _products(df: pd.DataFrame) -> None:
    with card("products"):
        heading("Top products by revenue", "Drag the slider to change how many products are shown")
        top_n = st.slider("Number of top products", min_value=5, max_value=20, value=10, key="top_n")
        show_chart(charts.top_products_chart(df, top_n), 120 + 34 * top_n)
    a, b = st.columns(2)
    with a:
        with card("category"):
            heading("Sales by category", "Share of total revenue")
            show_chart(charts.category_sales_chart(df), 380)
    with b:
        with card("treemap"):
            heading("Revenue contribution", "Category and product breakdown")
            show_chart(charts.revenue_contribution_chart(df), 380)


def _regions(df: pd.DataFrame) -> None:
    a, b = st.columns(2)
    with a:
        with card("region"):
            heading("Revenue by region", "Where sales are strongest")
            show_chart(charts.region_revenue_chart(df), 380)
    with b:
        with card("segment"):
            heading("Sales by customer segment", "Revenue per segment")
            show_chart(charts.segment_sales_chart(df), 380)


def _profitability(df: pd.DataFrame) -> None:
    a, b = st.columns([2, 1])
    with a:
        with card("profit"):
            heading("Profit distribution", "Spread of profit per order, by category")
            show_chart(charts.profit_distribution_chart(df), 400)
    with b:
        with card("gauge"):
            heading("Profit margin", "Red below 15%, green above 30%")
            show_chart(charts.profit_margin_gauge(df), 330)


def _raw_data(df: pd.DataFrame) -> None:
    with card("data"):
        heading("Filtered dataset", "Showing the first 500 rows. Download the CSV for the full data.")
        view = df.head(500).copy()
        view["OrderDate"] = view["OrderDate"].dt.strftime("%Y-%m-%d")
        table_html = view.to_html(index=False, border=0, classes="dtable", escape=True,
                                  float_format=lambda x: f"{x:,.2f}").replace("\n", "")
        st.markdown(f"<div class='tbl-wrap'>{table_html}</div>", unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.download_button(
            "⬇  Download filtered data as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_sales_data.csv",
            mime="text/csv",
        )


_RENDERERS = [_trends, _products, _regions, _profitability, _raw_data]


def render_sections(df: pd.DataFrame) -> None:
    """Section selector + the chosen section.

    A radio is used instead of st.tabs because st.tabs jumps back to the first
    tab whenever a widget (such as the slider) triggers a rerun.
    """
    st.markdown("<div class='sec-title'>Explore</div>", unsafe_allow_html=True)
    section = st.radio("Section", SECTIONS, horizontal=True, key="section", label_visibility="collapsed")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    _RENDERERS[SECTIONS.index(section)](df)
