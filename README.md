# 📊 Sales & Revenue Analysis Dashboard

An interactive Streamlit dashboard for exploring sales data: KPIs, trends, top products,
regions, customer segments and profitability — with 5 dark themes and filters.

## Features
- Load data from the **sample dataset**, an uploaded **CSV**, **Excel** or **SQLite** file
- KPI cards (revenue, profit, margin, AOV, monthly growth) and auto-generated insights
- Filters by year, region and category
- Interactive Plotly charts and CSV export of the filtered data

## Project structure
```
.
├── app.py                  # entry point
├── requirements.txt
├── data/
│   ├── sample_sales_data.csv
│   └── sample_sales_data.xlsx
└── dashboard/
    ├── config.py           # themes, fonts, paths
    ├── theme.py            # palette lookup + CSS injection
    ├── assets/style.css    # all styling
    ├── data_loader.py      # CSV / Excel / SQLite / SQL loading + validation
    ├── kpis.py             # KPI calculations + business insights
    ├── charts.py           # Plotly charts
    ├── components.py       # cards, headings, KPI card, chart wrapper
    ├── sidebar.py          # theme, data source, filters
    └── views.py            # hero, KPIs, insights and the 5 sections
```

## Run locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Required columns in your data
`OrderID, OrderDate, CustomerSegment, Region, ProductCategory, ProductName,
Quantity, UnitPrice, NetRevenue, Profit, OrderStatus`
