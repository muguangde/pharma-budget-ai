"""
Plotly chart helpers for PharmaBudget AI.

Pharma color palette:
  primary   = #1B4F72
  success   = #27AE60
  warning   = #E67E22
  danger    = #C0392B
  accent    = #2980B9
"""
from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Color constants
# ---------------------------------------------------------------------------
PRIMARY = "#1B4F72"
SUCCESS = "#27AE60"
WARNING = "#E67E22"
DANGER = "#C0392B"
ACCENT = "#2980B9"
LIGHT = "#AED6F1"
GRAY = "#BDC3C7"

PHARMA_PALETTE = [PRIMARY, ACCENT, SUCCESS, WARNING, DANGER, LIGHT, "#8E44AD", "#16A085"]


def _safe_df(data: list | None, columns: list) -> pd.DataFrame:
    """Return a DataFrame, or an empty one with given columns if data is empty/None."""
    if not data:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# 1. Budget vs Actual grouped bar
# ---------------------------------------------------------------------------

def budget_vs_actual_bar(dept_data: list) -> go.Figure:
    """Grouped bar chart: Allocated vs Actual vs Committed by department."""
    df = _safe_df(dept_data, ["department_name", "allocated", "actual", "committed"])

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="暂无部门数据")
        return fig

    dept_col = "department_name" if "department_name" in df.columns else df.columns[0]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="预算金额",
        x=df[dept_col],
        y=df.get("allocated", df.get("allocated_amount", 0)),
        marker_color="#1B4F72",
        text=[f"${v/1e6:.1f}M" for v in df.get("allocated", df.get("allocated_amount", [0]))],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        name="实际支出",
        x=df[dept_col],
        y=df.get("actual", df.get("actual_spent", 0)),
        marker_color="#27AE60",
        text=[f"${v/1e6:.1f}M" for v in df.get("actual", df.get("actual_spent", [0]))],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        name="已承诺",
        x=df[dept_col],
        y=df.get("committed", df.get("committed_amount", 0)),
        marker_color="#E67E22",
        text=[f"${v/1e6:.1f}M" for v in df.get("committed", df.get("committed_amount", [0]))],
        textposition="outside",
    ))

    fig.update_layout(
        barmode="group",
        title="各部门预算执行对比",
        xaxis_title="部门",
        yaxis_title="金额(M)",
        yaxis_tickformat="$,.0f",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=60),
        font=dict(family="Inter, sans-serif", size=12),
    )
    return fig


# ---------------------------------------------------------------------------
# 2. Utilization donut
# ---------------------------------------------------------------------------

def utilization_donut(dept_data: list) -> go.Figure:
    """Donut chart: budget utilization % by department."""
    df = _safe_df(dept_data, ["department_name", "actual", "allocated"])

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="暂无利用率数据")
        return fig

    dept_col = "department_name" if "department_name" in df.columns else df.columns[0]
    actual_col = "actual" if "actual" in df.columns else "actual_spent"
    alloc_col = "allocated" if "allocated" in df.columns else "allocated_amount"

    labels = df[dept_col].tolist() if dept_col in df.columns else []
    values = df[actual_col].tolist() if actual_col in df.columns else []

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.45,
        marker=dict(colors=PHARMA_PALETTE[:len(labels)]),
        texttemplate="%{label}<br>$%{value:,.0f}",
        hovertemplate="<b>%{label}</b><br>实际支出: $%{value:,.0f}<br>占比: %{percent}<extra></extra>",
    ))

    # Center annotation
    total_actual = sum(values) if values else 0
    total_alloc = df[alloc_col].sum() if alloc_col in df.columns else 0
    util_pct = (total_actual / total_alloc * 100) if total_alloc else 0

    fig.update_layout(
        title="预算利用率分布",
        annotations=[dict(
            text=f"<b>{util_pct:.1f}%</b><br>利用率",
            x=0.5, y=0.5, font_size=16, showarrow=False,
            font=dict(color=PRIMARY),
        )],
        showlegend=True,
        legend=dict(orientation="v", x=1.05),
        paper_bgcolor="white",
        margin=dict(t=60, b=20, l=20, r=120),
        font=dict(family="Inter, sans-serif", size=12),
    )
    return fig


# ---------------------------------------------------------------------------
# 3. Monthly spend line chart
# ---------------------------------------------------------------------------

def monthly_spend_line(transactions: list) -> go.Figure:
    """Line chart: cumulative spend by month, colored by transaction type."""
    df = _safe_df(transactions, ["transaction_date", "amount", "transaction_type"])

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="暂无交易数据")
        return fig

    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df = df.dropna(subset=["transaction_date"])
    df["month"] = df["transaction_date"].dt.to_period("M").dt.to_timestamp()

    type_colors = {"Actual": ACCENT, "Commitment": WARNING, "Forecast": GRAY}
    type_labels = {"Actual": "实际支出", "Commitment": "承诺付款", "Forecast": "预测支出"}
    fig = go.Figure()

    for t_type in df["transaction_type"].unique():
        subset = df[df["transaction_type"] == t_type].groupby("month")["amount"].sum().reset_index()
        subset = subset.sort_values("month")
        subset["cumulative"] = subset["amount"].cumsum()
        color = type_colors.get(t_type, PRIMARY)
        display_name = type_labels.get(t_type, t_type)
        fig.add_trace(go.Scatter(
            x=subset["month"],
            y=subset["cumulative"],
            mode="lines+markers",
            name=display_name,
            line=dict(color=color, width=2),
            marker=dict(size=6),
            hovertemplate=f"<b>{display_name}</b><br>月份: %{{x|%b %Y}}<br>累计金额: $%{{y:,.0f}}<extra></extra>",
        ))

    fig.update_layout(
        title="月度支出趋势",
        xaxis_title="月份",
        yaxis_title="累计金额(百万)",
        yaxis_tickformat="$,.0f",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=40),
        font=dict(family="Inter, sans-serif", size=12),
        hovermode="x unified",
    )
    return fig


# ---------------------------------------------------------------------------
# 4. Variance heatmap
# ---------------------------------------------------------------------------

def variance_heatmap(budgets: list) -> go.Figure:
    """Color table: variance % by department x category. Red=over, Green=under."""
    df = _safe_df(budgets, ["department_name", "category", "allocated_amount", "actual_spent"])

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="暂无预算数据，无法生成热力图")
        return fig

    # Compute variance pct: positive = under budget (good), negative = over budget (bad)
    alloc_col = "allocated_amount" if "allocated_amount" in df.columns else "allocated"
    actual_col = "actual_spent" if "actual_spent" in df.columns else "actual"
    dept_col = "department_name" if "department_name" in df.columns else df.columns[0]

    df["variance_pct"] = df.apply(
        lambda r: round((r[alloc_col] - r[actual_col]) / r[alloc_col] * 100, 1)
        if r.get(alloc_col, 0) else 0,
        axis=1,
    )

    # Pivot
    try:
        pivot = df.pivot_table(
            index=dept_col, columns="category", values="variance_pct", aggfunc="mean"
        ).fillna(0)
    except Exception:
        fig = go.Figure()
        fig.update_layout(title="数据不足，无法渲染热力图")
        return fig

    # Custom diverging colorscale: red (over) → white (on target) → green (under)
    colorscale = [
        [0.0, DANGER],
        [0.5, "#FFFFFF"],
        [1.0, SUCCESS],
    ]

    # Annotation text for each cell
    text_vals = [[f"{v:.1f}%" for v in row] for row in pivot.values]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=colorscale,
        zmid=0,
        text=text_vals,
        texttemplate="%{text}",
        hovertemplate="<b>%{y}</b> / %{x}<br>方差: %{z:.1f}%<extra></extra>",
        colorbar=dict(title="方差 %", tickformat=".0f"),
    ))

    fig.update_layout(
        title="方差热力图",
        xaxis_title="预算类别",
        yaxis_title="部门",
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=80, l=150, r=60),
        font=dict(family="Inter, sans-serif", size=11),
    )
    return fig


# ---------------------------------------------------------------------------
# 5. Forecast confidence chart
# ---------------------------------------------------------------------------

def forecast_confidence_chart(forecast_data: dict) -> go.Figure:
    """Line chart with confidence bands for monthly forecast."""
    fig = go.Figure()

    if not forecast_data:
        fig.update_layout(title="暂无预测数据")
        return fig

    # Expected keys: monthly_forecast list of {month, predicted, lower_bound, upper_bound}
    monthly = forecast_data.get("monthly_forecast", [])
    if not monthly:
        fig.update_layout(title="预测数据不含月度明细")
        return fig

    df = pd.DataFrame(monthly)
    if "month" not in df.columns:
        fig.update_layout(title="预测数据缺少'month'字段")
        return fig

    df["month"] = pd.to_datetime(df["month"], errors="coerce")
    df = df.sort_values("month")

    predicted = df.get("predicted", df.get("amount", None))
    lower = df.get("lower_bound", None)
    upper = df.get("upper_bound", None)

    if predicted is not None:
        # Confidence band
        if upper is not None and lower is not None:
            fig.add_trace(go.Scatter(
                x=pd.concat([df["month"], df["month"][::-1]]),
                y=pd.concat([upper, lower[::-1]]),
                fill="toself",
                fillcolor=f"rgba(41, 128, 185, 0.15)",
                line=dict(color="rgba(255,255,255,0)"),
                name="置信区间",
                showlegend=True,
            ))

        fig.add_trace(go.Scatter(
            x=df["month"],
            y=predicted,
            mode="lines+markers",
            name="预测支出",
            line=dict(color=ACCENT, width=2),
            marker=dict(size=7),
        ))

    fig.update_layout(
        title="支出预测（含置信区间）",
        xaxis_title="月份",
        yaxis_title="预测金额(M)",
        yaxis_tickformat="$,.0f",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=40),
        font=dict(family="Inter, sans-serif", size=12),
        hovermode="x unified",
    )
    return fig


# ---------------------------------------------------------------------------
# 6. Risk scatter
# ---------------------------------------------------------------------------

def risk_scatter(risk_data: dict) -> go.Figure:
    """Bubble scatter: probability x impact, size=budget at risk."""
    fig = go.Figure()

    if not risk_data:
        fig.update_layout(title="暂无风险数据")
        return fig

    risks = risk_data.get("risks", risk_data.get("risk_items", []))
    if not risks:
        fig.update_layout(title="风险数据中无风险条目")
        return fig

    df = pd.DataFrame(risks)

    # Normalize expected columns
    prob_col = next((c for c in ["probability", "likelihood", "prob"] if c in df.columns), None)
    impact_col = next((c for c in ["impact", "severity", "impact_score"] if c in df.columns), None)
    budget_col = next((c for c in ["budget_at_risk", "budget", "financial_impact"] if c in df.columns), None)
    name_col = next((c for c in ["name", "risk_name", "description"] if c in df.columns), None)

    if prob_col is None or impact_col is None:
        fig.update_layout(title="风险数据缺少概率/影响字段")
        return fig

    x = pd.to_numeric(df[prob_col], errors="coerce").fillna(0.5)
    y = pd.to_numeric(df[impact_col], errors="coerce").fillna(0.5)
    sizes = pd.to_numeric(df[budget_col], errors="coerce").fillna(1e5) / 1e5 * 20 if budget_col else [20] * len(df)
    sizes = sizes.clip(lower=10, upper=60)

    names = df[name_col].tolist() if name_col else [f"风险 {i+1}" for i in range(len(df))]

    # Color by risk level if available
    risk_level_col = next((c for c in ["risk_level", "level", "severity_label"] if c in df.columns), None)
    level_colors = {"High": DANGER, "Medium": WARNING, "Low": SUCCESS}
    if risk_level_col:
        colors = [level_colors.get(str(lv), ACCENT) for lv in df[risk_level_col]]
    else:
        colors = PHARMA_PALETTE[:len(df)]

    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="markers+text",
        marker=dict(
            size=sizes,
            color=colors,
            opacity=0.8,
            line=dict(width=1, color="white"),
        ),
        text=names,
        textposition="top center",
        hovertemplate="<b>%{text}</b><br>技术成功概率: %{x:.2f}<br>风险金额(M): %{y:.2f}<extra></extra>",
    ))

    # Quadrant lines
    fig.add_hline(y=0.5, line_dash="dash", line_color=GRAY, opacity=0.5)
    fig.add_vline(x=0.5, line_dash="dash", line_color=GRAY, opacity=0.5)

    fig.update_layout(
        title="研发风险矩阵",
        xaxis=dict(title="技术成功概率", range=[0, 1], tickformat=".0%"),
        yaxis=dict(title="风险金额(M)", range=[0, 1], tickformat=".0%"),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=60, l=60, r=40),
        font=dict(family="Inter, sans-serif", size=12),
    )
    return fig


# ---------------------------------------------------------------------------
# 7. Pipeline Gantt
# ---------------------------------------------------------------------------

PHASE_COLORS = {
    "Preclinical": "#8E44AD",
    "Phase I": PRIMARY,
    "Phase II": ACCENT,
    "Phase III": SUCCESS,
    "NDA/BLA": WARNING,
    "Approved": "#27AE60",
    "Discontinued": GRAY,
}

RISK_COLORS = {
    "Low": SUCCESS,
    "Medium": WARNING,
    "High": DANGER,
}


def pipeline_gantt(projects: list) -> go.Figure:
    """Horizontal bar Gantt: projects by phase, colored by risk level."""
    if not projects:
        fig = go.Figure()
        fig.update_layout(title="暂无项目数据")
        return fig

    df = pd.DataFrame(projects)

    # Normalize date columns
    for col in ["start_date", "expected_end_date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    today = pd.Timestamp.now()
    df["start_date"] = df["start_date"].fillna(today)
    df["expected_end_date"] = df["expected_end_date"].fillna(today + pd.Timedelta(days=180))

    name_col = "name" if "name" in df.columns else df.columns[0]
    risk_col = "risk_level" if "risk_level" in df.columns else None
    phase_col = "phase" if "phase" in df.columns else None

    fig = go.Figure()

    for i, row in df.iterrows():
        name = row.get(name_col, f"项目 {i}")
        start = row["start_date"]
        end = row["expected_end_date"]
        risk = row.get(risk_col, "Medium") if risk_col else "Medium"
        phase = row.get(phase_col, "未知") if phase_col else "未知"

        bar_color = RISK_COLORS.get(str(risk), ACCENT)
        phase_color = PHASE_COLORS.get(str(phase), PRIMARY)

        duration_days = max((end - start).days, 1)

        fig.add_trace(go.Bar(
            x=[duration_days],
            y=[name],
            base=[start.timestamp() * 1000],
            orientation="h",
            marker=dict(color=bar_color, opacity=0.8, line=dict(width=0.5, color="white")),
            name=str(phase),
            hovertemplate=(
                f"<b>{name}</b><br>"
                f"研发阶段: {phase}<br>"
                f"风险评分: {risk}<br>"
                f"开始: {start.strftime('%Y-%m-%d')}<br>"
                f"结束: {end.strftime('%Y-%m-%d')}<br>"
                f"持续天数: {duration_days} 天"
                "<extra></extra>"
            ),
            showlegend=False,
        ))

    fig.update_layout(
        title="研发项目甘特图",
        xaxis=dict(
            type="date",
            title="时间",
        ),
        yaxis=dict(title="项目", autorange="reversed"),
        barmode="overlay",
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(t=60, b=60, l=200, r=40),
        font=dict(family="Inter, sans-serif", size=11),
        height=max(300, len(projects) * 45 + 100),
    )

    # Add today line
    fig.add_vline(
        x=today,
        line_dash="dot",
        line_color=DANGER,
        annotation_text="今日",
        annotation_position="top",
    )

    return fig
