"""KPI calculations. Only "Completed" orders count towards revenue and profit."""
import pandas as pd


def completed(df):
    return df[df["OrderStatus"] == "Completed"]


def total_sales(df):
    return int(completed(df)["Quantity"].sum())


def total_revenue(df):
    return float(completed(df)["NetRevenue"].sum())


def total_orders(df):
    return int(df["OrderID"].nunique())


def average_order_value(df):
    c = completed(df)
    n = c["OrderID"].nunique()
    return float(c["NetRevenue"].sum() / n) if n else 0.0


def total_profit(df):
    return float(completed(df)["Profit"].sum())


def profit_margin(df):
    rev = total_revenue(df)
    return float(total_profit(df) / rev * 100) if rev else 0.0


def monthly_trend(df):
    c = completed(df)
    if c.empty:
        return pd.DataFrame(columns=["Month", "Revenue", "Profit", "Orders"])
    return (
        c.set_index("OrderDate").resample("ME")
        .agg(Revenue=("NetRevenue", "sum"), Profit=("Profit", "sum"), Orders=("OrderID", "nunique"))
        .reset_index().rename(columns={"OrderDate": "Month"})
    )


def monthly_revenue_growth(df):
    """Percentage change between the latest month and the previous month."""
    m = monthly_trend(df)
    if len(m) < 2 or m["Revenue"].iloc[-2] == 0:
        return 0.0
    return float((m["Revenue"].iloc[-1] - m["Revenue"].iloc[-2]) / m["Revenue"].iloc[-2] * 100)


def top_by(df, col, n=10):
    return (
        completed(df).groupby(col, as_index=False)
        .agg(Revenue=("NetRevenue", "sum"), UnitsSold=("Quantity", "sum"),
             Orders=("OrderID", "nunique"), Profit=("Profit", "sum"))
        .sort_values("Revenue", ascending=False).head(n)
    )


def generate_business_insights(df):
    out = []
    if completed(df).empty:
        return ["There are no completed orders in the current selection."]

    p = top_by(df, "ProductName", 1).iloc[0]
    out.append(f"**{p['ProductName']}** is the top-performing product, generating "
               f"${p['Revenue']:,.2f} in revenue from {int(p['UnitsSold'])} units sold.")

    c = top_by(df, "ProductCategory", 1).iloc[0]
    share = c["Revenue"] / total_revenue(df) * 100
    out.append(f"The **{c['ProductCategory']}** category leads all categories, "
               f"contributing {share:.1f}% of total revenue.")

    r = top_by(df, "Region", 1).iloc[0]
    out.append(f"**{r['Region']}** is the strongest region with ${r['Revenue']:,.2f} "
               f"in revenue across {int(r['Orders'])} orders.")

    g = monthly_revenue_growth(df)
    if g > 0:
        out.append(f"Revenue grew **{g:.1f}%** month-over-month in the most recent period.")
    elif g < 0:
        out.append(f"Revenue declined **{abs(g):.1f}%** month-over-month in the most recent period.")

    m = profit_margin(df)
    if m >= 30:
        out.append(f"Profit margin is healthy at **{m:.1f}%**, indicating efficient pricing and cost control.")
    elif m < 15:
        out.append(f"Profit margin is relatively low at **{m:.1f}%**; consider reviewing discounts or costs.")

    bad = df[df["OrderStatus"] != "Completed"]["OrderID"].nunique()
    rate = bad / df["OrderID"].nunique() * 100
    if rate > 10:
        out.append(f"Returned/cancelled orders account for **{rate:.1f}%** of all orders, worth investigating.")
    return out
