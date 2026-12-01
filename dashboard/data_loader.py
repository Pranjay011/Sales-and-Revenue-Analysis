"""Data loading (CSV / Excel / SQLite / SQL connection) and validation."""
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from .config import DEFAULT_DATASET


REQUIRED_COLUMNS = [
    "OrderID", "OrderDate", "CustomerSegment", "Region", "ProductCategory",
    "ProductName", "Quantity", "UnitPrice", "NetRevenue", "Profit", "OrderStatus",
]


class DataLoadError(Exception):
    """Raised when data cannot be loaded or fails validation."""


def clean_and_validate(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        raise DataLoadError("The uploaded file contains no data.")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataLoadError(f"The dataset is missing the following required columns: {', '.join(missing)}")

    df = df.copy()
    df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
    df = df.dropna(subset=["OrderDate"])

    numeric_cols = ["Quantity", "UnitPrice", "NetRevenue", "Profit"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=numeric_cols)

    for col in ["DiscountPercent", "GrossRevenue", "DiscountAmount", "TotalCost", "UnitCost"]:
        if col not in df.columns:
            df[col] = 0
    for col in ["SalesRep", "PaymentMethod"]:
        if col not in df.columns:
            df[col] = "Unknown"

    if df.empty:
        raise DataLoadError("No valid rows remained after cleaning the dataset.")
    return df.reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_csv(file_or_path) -> pd.DataFrame:
    try:
        df = pd.read_csv(file_or_path)
    except Exception as exc:  # noqa: BLE001
        raise DataLoadError(f"Could not read CSV file: {exc}") from exc
    return clean_and_validate(df)


@st.cache_data(show_spinner=False)
def load_excel(file_or_path, sheet_name=0) -> pd.DataFrame:
    try:
        df = pd.read_excel(file_or_path, sheet_name=sheet_name, engine="openpyxl")
    except Exception as exc:  # noqa: BLE001
        raise DataLoadError(f"Could not read Excel file: {exc}") from exc
    return clean_and_validate(df)


@st.cache_data(show_spinner=False)
def load_sqlite(db_path, table_name: str = "sales") -> pd.DataFrame:
    try:
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        conn.close()
    except Exception as exc:  # noqa: BLE001
        raise DataLoadError(f"Could not read SQLite database: {exc}") from exc
    return clean_and_validate(df)


def load_sql_connection(connection_string: str, query: str = "SELECT * FROM sales") -> pd.DataFrame:
    """Load data from MySQL / PostgreSQL (for programmatic use; not exposed in the UI).
    Example: mysql+pymysql://user:password@host:3306/dbname
    Requires `pip install sqlalchemy` and a driver (pymysql / psycopg2-binary)."""
    try:
        from sqlalchemy import create_engine
        df = pd.read_sql(query, create_engine(connection_string))
    except Exception as exc:  # noqa: BLE001
        raise DataLoadError(f"Could not connect to database: {exc}") from exc
    return clean_and_validate(df)


def default_dataset_path() -> Path:
    return DEFAULT_DATASET
