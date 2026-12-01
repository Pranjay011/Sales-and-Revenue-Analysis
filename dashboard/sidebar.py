"""Sidebar: theme picker, data source selection and filters."""
import tempfile

import pandas as pd
import streamlit as st

from .config import THEMES
from .data_loader import DataLoadError, default_dataset_path, load_csv, load_excel, load_sqlite

ALL = "All"


def render_sidebar() -> tuple[pd.DataFrame, str]:
    """Draw the sidebar and return (filtered_df, source_type).

    Calls st.stop() when there is no data or the filters match nothing.
    """
    # Theme  |  Step 1: Data source  |  Step 2: Filters (only three)
    st.sidebar.title("📊 Dashboard Controls")
    source_box = st.sidebar.container()
    filter_box = st.sidebar.container()
    theme_box = st.sidebar.container()  # created last so it always sits at the bottom

    with theme_box:
        st.markdown("---")
        st.selectbox("🎨 Theme", list(THEMES), key="theme")

    df, load_error = None, None
    with source_box:
        st.markdown("### 1. Data Source")
        source_type = st.radio(
            "Select a data source",
            ["Sample Dataset", "Upload CSV", "Upload Excel", "SQLite Database"],
            key="source",
        )
        try:
            if source_type == "Sample Dataset":
                df = load_csv(default_dataset_path())
            elif source_type == "Upload CSV":
                up = st.file_uploader("Upload a CSV file", type=["csv"])
                df = load_csv(up) if up is not None else None
            elif source_type == "Upload Excel":
                up = st.file_uploader("Upload an Excel file", type=["xlsx"])
                df = load_excel(up) if up is not None else None
            else:
                up = st.file_uploader("Upload a SQLite .db file", type=["db", "sqlite"])
                table_name = st.text_input("Table name", value="sales")
                if up is not None:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as tmp:
                        tmp.write(up.getvalue())
                    df = load_sqlite(tmp.name, table_name=table_name)
        except DataLoadError as exc:
            load_error = str(exc)
        if load_error:
            st.error(f"⚠️ {load_error}")

    if df is None:
        st.markdown(
            "<div class='hero'><div><div class='eyebrow'><span class='dot'></span>Sales intelligence</div>"
            "<h1>Sales &amp; Revenue <span class='grad'>Analysis</span></h1>"
            "<p>No data has been loaded yet. Select <b>Sample Dataset</b> in the sidebar or upload your own file. "
            "The sample dataset requires <code>data/sample_sales_data.csv</code> to be placed next to app.py.</p>"
            "</div></div>",
            unsafe_allow_html=True,
        )
        st.stop()

    # ---- Filters: three simple dropdowns, each with an "All" option ----
    years = [ALL] + sorted(df["OrderDate"].dt.year.unique().tolist(), reverse=True)
    regions = [ALL] + sorted(df["Region"].unique().tolist())
    categories = [ALL] + sorted(df["ProductCategory"].unique().tolist())

    # Reset a filter if its previously selected value does not exist in the new dataset
    for key, options in (("f_year", years), ("f_region", regions), ("f_category", categories)):
        if st.session_state.get(key, ALL) not in options:
            st.session_state[key] = ALL


    def reset_filters():
        st.session_state["f_year"] = ALL
        st.session_state["f_region"] = ALL
        st.session_state["f_category"] = ALL


    with filter_box:
        st.markdown("---")
        st.markdown("### 2. Filters")
        sel_year = st.selectbox("📅 Year", years, key="f_year")
        sel_region = st.selectbox("🌍 Region", regions, key="f_region")
        sel_category = st.selectbox("🏷️ Category", categories, key="f_category")
        st.button("🔄 Reset filters", on_click=reset_filters)

    # ---- Apply filters ----
    filtered_df = df
    if sel_year != ALL:
        filtered_df = filtered_df[filtered_df["OrderDate"].dt.year == sel_year]
    if sel_region != ALL:
        filtered_df = filtered_df[filtered_df["Region"] == sel_region]
    if sel_category != ALL:
        filtered_df = filtered_df[filtered_df["ProductCategory"] == sel_category]

    if filtered_df.empty:
        st.warning("No data matches the selected filters. Please change the filters or click Reset.")
        st.stop()

    return filtered_df, source_type
