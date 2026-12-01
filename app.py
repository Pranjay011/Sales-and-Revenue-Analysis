"""
Sales & Revenue Analysis Dashboard
==================================
Entry point.  Run with:

    python -m streamlit run app.py
"""
import streamlit as st

st.set_page_config(
    page_title="Sales & Revenue Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:  # Attempt to switch Streamlit to its dark base theme (newer versions)
    st._config.set_option("theme.base", "dark")
except Exception:  # noqa: BLE001
    pass

from dashboard.sidebar import render_sidebar  # noqa: E402
from dashboard.theme import inject_styles  # noqa: E402
from dashboard.views import render_hero, render_insights, render_kpis, render_sections  # noqa: E402

inject_styles()
filtered_df, source_type = render_sidebar()   # theme + data source + filters (may st.stop())

render_hero(filtered_df, source_type)
render_kpis(filtered_df)
render_insights(filtered_df)
render_sections(filtered_df)
