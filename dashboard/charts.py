"""Plotly charts. All of them read the active theme through colors()."""
import plotly.express as px
import plotly.graph_objects as go

from .config import FONT_HEAD
from .kpis import completed, monthly_trend, profit_margin, top_by
from .theme import colors, rgba


def color_scale():
    _, ACCENT, *_ = colors()
    return [[0, rgba(ACCENT, 0.30)], [1, ACCENT]]


def round_corners(fig: go.Figure, radius: int = 8) -> None:
    try:  # rounded bars are supported only in newer Plotly versions
        fig.update_traces(marker_cornerradius=radius)
    except Exception:  # noqa: BLE001
        pass


def revenue_trend_chart(df, metric="Revenue"):
    PAL, ACCENT, *_ = colors()
    t = monthly_trend(df)
    is_money = metric != "Orders"
    fig = go.Figure(go.Scatter(
        x=t["Month"], y=t[metric], mode="lines+markers", name=metric,
        line=dict(color=ACCENT, width=3, shape="spline", smoothing=0.7),
        marker=dict(size=7, color=PAL["bg"], line=dict(color=ACCENT, width=2)),
        fill="tozeroy", fillcolor=rgba(ACCENT, 0.14),
        hovertemplate=("%{y:$,.0f}" if is_money else "%{y:,}") + "<extra>" + metric + "</extra>",
    ))
    fig.update_layout(hovermode="x unified")
    fig.update_yaxes(tickprefix="$" if is_money else "", tickformat="~s")
    fig.update_xaxes(rangeselector=dict(
        buttons=[dict(count=3, label="3M", step="month", stepmode="backward"),
                 dict(count=6, label="6M", step="month", stepmode="backward"),
                 dict(count=1, label="1Y", step="year", stepmode="backward"),
                 dict(step="all", label="All")],
        bgcolor=PAL["sf2"], activecolor=rgba(ACCENT, 0.55), bordercolor=PAL["bd"],
        font=dict(color=PAL["tx"]),
    ))
    return fig


def monthly_sales_trend_chart(df):
    _, _, ACCENT2, *_ = colors()
    t = monthly_trend(df)
    fig = px.bar(t, x="Month", y="Orders", color_discrete_sequence=[ACCENT2])
    fig.update_traces(hovertemplate="%{y:,} orders<extra></extra>")
    fig.update_layout(xaxis_title="", yaxis_title="")
    round_corners(fig, 6)
    return fig


def top_products_chart(df, n=10):
    d = top_by(df, "ProductName", n).sort_values("Revenue")
    fig = px.bar(d, x="Revenue", y="ProductName", orientation="h", text="Revenue",
                 color="Revenue", color_continuous_scale=color_scale())
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>%{x:$,.0f}<extra></extra>")
    fig.update_layout(yaxis_title="", xaxis_title="", coloraxis_showscale=False)
    fig.update_xaxes(showgrid=False, showticklabels=False, range=[0, float(d["Revenue"].max()) * 1.2])
    round_corners(fig, 8)
    return fig


def category_sales_chart(df):
    PAL, *_ = colors()
    d = top_by(df, "ProductCategory", 20)
    fig = px.pie(d, names="ProductCategory", values="Revenue", hole=0.62, color_discrete_sequence=PAL["cw"])
    fig.update_traces(textinfo="percent", textfont=dict(color="#0B0B12", size=13),
                      marker=dict(line=dict(color=PAL["sf"], width=3)),
                      hovertemplate="%{label}<br>%{value:$,.0f} (%{percent})<extra></extra>")
    fig.update_layout(legend=dict(orientation="h", y=-0.1))
    return fig


def region_revenue_chart(df):
    d = top_by(df, "Region", 20).sort_values("Revenue")
    fig = px.bar(d, x="Revenue", y="Region", orientation="h", text="Revenue",
                 color="Revenue", color_continuous_scale=color_scale())
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>%{x:$,.0f}<extra></extra>")
    fig.update_layout(yaxis_title="", xaxis_title="", coloraxis_showscale=False)
    fig.update_xaxes(showgrid=False, showticklabels=False, range=[0, float(d["Revenue"].max()) * 1.2])
    round_corners(fig, 8)
    return fig


def segment_sales_chart(df):
    PAL, *_ = colors()
    d = top_by(df, "CustomerSegment", 20)
    fig = px.bar(d, x="CustomerSegment", y="Revenue", text="Revenue",
                 color="CustomerSegment", color_discrete_sequence=PAL["cw"])
    fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False,
                      hovertemplate="%{x}<br>%{y:$,.0f}<extra></extra>")
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
    fig.update_yaxes(showgrid=False, showticklabels=False)
    round_corners(fig, 10)
    return fig


def revenue_contribution_chart(df):
    PAL, *_ = colors()
    d = (completed(df).groupby(["ProductCategory", "ProductName"], as_index=False)["NetRevenue"]
         .sum().rename(columns={"NetRevenue": "Revenue"}))
    fig = px.treemap(d, path=["ProductCategory", "ProductName"], values="Revenue",
                     color="ProductCategory", color_discrete_sequence=PAL["cw"])
    fig.update_traces(textinfo="label+percent parent", textfont=dict(color="#0B0B12"),
                      marker=dict(line=dict(color=PAL["sf"], width=2)),
                      hovertemplate="%{label}<br>%{value:$,.0f}<extra></extra>")
    fig.update_layout(coloraxis_showscale=False)
    return fig


def profit_distribution_chart(df):
    PAL, *_ = colors()
    fig = px.box(completed(df), x="ProductCategory", y="Profit",
                 color="ProductCategory", color_discrete_sequence=PAL["cw"])
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
    fig.update_yaxes(tickprefix="$")
    return fig


def profit_margin_gauge(df):
    PAL, ACCENT, *_ = colors()
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=profit_margin(df), number=dict(suffix="%", font=dict(family=FONT_HEAD, size=44)),
        gauge={"axis": {"range": [0, 60], "tickcolor": PAL["mu"]},
               "bar": {"color": ACCENT, "thickness": 0.28}, "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "steps": [{"range": [0, 15], "color": "rgba(251,113,133,.25)"},
                         {"range": [15, 30], "color": "rgba(251,191,36,.22)"},
                         {"range": [30, 60], "color": "rgba(52,211,153,.22)"}]},
    ))
    return fig
