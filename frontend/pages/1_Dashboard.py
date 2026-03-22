"""
第1页：执行仪表盘
自动加载预算汇总、告警和在研项目。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import time

import pandas as pd
import streamlit as st

from utils.api_client import (
    get_alerts,
    get_budget_summary,
    get_departments,
    get_projects,
    trigger_analysis,
    poll_result,
    health_check,
)
from utils.charts import budget_vs_actual_bar, utilization_donut

# ---------------------------------------------------------------------------
# 页面配置（多页面模式下 set_page_config 仅首次有效）
# ---------------------------------------------------------------------------
try:
    st.set_page_config(
        page_title="执行仪表盘 · 医药预算管理",
        page_icon="📊",
        layout="wide",
    )
except Exception:
    pass

# 会话状态默认值
if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1

# ---------------------------------------------------------------------------
# 严重程度徽章 CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 600;
}
.badge-critical { background: #FADBD8; color: #C0392B; }
.badge-high     { background: #FDEBD0; color: #E67E22; }
.badge-medium   { background: #FEF9E7; color: #D4AC0D; }
.badge-low      { background: #D5F5E3; color: #1E8449; }

[data-testid="metric-container"] {
    background: #F4F6F7;
    border: 1px solid #D5D8DC;
    border-radius: 8px;
    padding: 12px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}
h1, h2, h3 { color: #1B4F72; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 页面标题
# ---------------------------------------------------------------------------
st.title("📊 执行仪表盘")
fy_label = st.session_state.get("fy_selector", 2025)
st.caption(f"财政年度 {fy_label} · 实时预算执行智能监控")

# 后端连通性检查
if not health_check():
    st.error(
        "⚠️ 后端服务不可达。请先启动服务器：\n\n"
        "`uvicorn backend.main:app --reload`"
    )
    st.stop()

# ---------------------------------------------------------------------------
# 数据加载
# ---------------------------------------------------------------------------
year_id = st.session_state.fiscal_year_id

col_refresh, col_spacer = st.columns([1, 6])
with col_refresh:
    do_refresh = st.button("🔄 刷新数据", use_container_width=True)


@st.cache_data(ttl=30)
def load_dashboard_data(year_id: int):
    summary  = get_budget_summary(year_id=year_id)
    alerts   = get_alerts()
    projects = get_projects()
    return summary, alerts, projects


if do_refresh:
    st.cache_data.clear()

with st.spinner("正在加载仪表盘数据..."):
    summary, alerts, projects = load_dashboard_data(year_id)

# ---------------------------------------------------------------------------
# 第一节：KPI 指标卡片行
# ---------------------------------------------------------------------------
st.markdown("### KPI 核心指标")

total_alloc  = summary.get("total_allocated", 0)  if summary  else 0
total_actual = summary.get("total_actual", 0)      if summary  else 0
total_commit = summary.get("total_committed", 0)   if summary  else 0
util_pct     = summary.get("utilization_pct", 0)   if summary  else 0
active_projs = [p for p in projects if p.get("status") == "Active"] if projects else []

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric(
        label="📦 总预算规模",
        value=f"¥{total_alloc/1e6:.1f}M" if total_alloc else "¥0.0M",
        help="当前财政年度全部预算行合计金额",
    )

with m2:
    ytd_delta = f"{util_pct:.1f}% 利用率" if total_alloc else None
    st.metric(
        label="💸 YTD实际支出",
        value=f"¥{total_actual/1e6:.1f}M" if total_actual else "¥0.0M",
        delta=ytd_delta,
        help="本年度截至今日的实际支出总额",
    )

with m3:
    util_delta = util_pct - 60.0
    st.metric(
        label="📈 预算利用率",
        value=f"{util_pct:.1f}%",
        delta=f"{util_delta:+.1f}pp vs 目标60%",
        delta_color="normal",
        help="实际支出占预算总额的百分比",
    )

with m4:
    st.metric(
        label="🔬 在研项目",
        value=f"{len(active_projs)} 个",
        delta=f"{len(projects) - len(active_projs)} 个非活跃" if projects else None,
        delta_color="off",
        help="当前处于活跃状态的研发项目数量",
    )

# ---------------------------------------------------------------------------
# 第二节：图表行（利用率甜甜圈 + 预算 vs 实际条形图）
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 部门预算分析")

chart_col1, chart_col2 = st.columns(2)

dept_data = summary.get("by_department", []) if summary else []

with chart_col1:
    st.markdown("#### 部门预算利用率")
    if dept_data:
        fig_donut = utilization_donut(dept_data)
        # 更新为中文标题
        fig_donut.update_layout(
            title="部门预算利用率",
            annotations=[dict(
                text=f"<b>{util_pct:.1f}%</b><br>利用率",
                x=0.5, y=0.5, font_size=16, showarrow=False,
                font=dict(color="#1B4F72"),
            )],
        )
        st.plotly_chart(fig_donut, use_container_width=True)
    else:
        st.info("暂无部门数据，请先加载演示数据。")

with chart_col2:
    st.markdown("#### 各部门预算 vs 实际支出")
    if dept_data:
        fig_bar = budget_vs_actual_bar(dept_data)
        fig_bar.update_layout(
            title="各部门预算 vs 实际支出",
            xaxis_title="部门",
            yaxis_title="金额（元）",
        )
        # 更新图例为中文
        for trace in fig_bar.data:
            name_map = {"Allocated": "预算金额", "Actual Spent": "实际支出", "Committed": "已承诺"}
            trace.name = name_map.get(trace.name, trace.name)
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("暂无部门数据。")

# ---------------------------------------------------------------------------
# 第三节：预算告警
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### ⚠️ 预算告警")

# 告警类型中文映射
ALERT_TYPE_MAP = {
    "Overspend":        "超支预警",
    "UnderUtilization": "预算闲置",
    "ForecastRisk":     "预测风险",
    "ComplianceFlag":   "合规标记",
}

# 严重程度中文映射及图标
SEVERITY_MAP = {
    "Critical": ("严重", "🔴"),
    "High":     ("高",   "🟠"),
    "Medium":   ("中",   "🟡"),
    "Low":      ("低",   "🟢"),
}

# 严重程度背景色映射
SEVERITY_BG = {
    "Critical": "background-color: #FADBD8; color: #C0392B; font-weight: bold",
    "High":     "background-color: #FDEBD0; color: #E67E22; font-weight: bold",
    "Medium":   "background-color: #FEF9E7; color: #D4AC0D",
    "Low":      "background-color: #D5F5E3; color: #1E8449",
}

open_alerts = [a for a in alerts if not a.get("is_resolved", False)] if alerts else []

if not open_alerts:
    st.success("✅ 暂无待处理告警，所有预算均在可接受阈值内。")
else:
    sev_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    open_alerts_sorted = sorted(
        open_alerts,
        key=lambda a: sev_order.get(a.get("severity", "Low"), 99),
    )

    alert_rows = []
    for a in open_alerts_sorted:
        sev_en  = a.get("severity", "Low")
        sev_zh, sev_icon = SEVERITY_MAP.get(sev_en, ("低", "🟢"))
        atype_en = a.get("alert_type", "—")
        atype_zh = ALERT_TYPE_MAP.get(atype_en, atype_en)

        alert_rows.append({
            "严重程度": f"{sev_icon} {sev_zh}",
            "_severity_raw": sev_en,
            "部门":     f"预算#{a.get('budget_id', '—')}",
            "告警类型": atype_zh,
            "说明":     a.get("message", ""),
            "状态":     "待处理" if not a.get("is_resolved") else "已解决",
            "创建时间": (a.get("created_at", "") or "")[:10],
        })

    df_alerts = pd.DataFrame(alert_rows)

    def _color_severity_row(val):
        # extract raw severity from display string
        for sev_en, (sev_zh, icon) in SEVERITY_MAP.items():
            if f"{icon} {sev_zh}" == val:
                return SEVERITY_BG.get(sev_en, "")
        return ""

    display_cols = ["严重程度", "部门", "告警类型", "说明", "状态", "创建时间"]
    styled = (
        df_alerts[display_cols]
        .style
        .applymap(_color_severity_row, subset=["严重程度"])
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)
    st.caption(f"共 {len(open_alerts_sorted)} 条待处理告警 — 可在【预算管理】页面进行处理")

# ---------------------------------------------------------------------------
# 第四节：在研项目管道
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 🔬 在研项目管道")

# 研发阶段中文映射
PHASE_MAP = {
    "Preclinical": "临床前",
    "Phase I":     "一期临床",
    "Phase II":    "二期临床",
    "Phase III":   "三期临床",
    "NDA/BLA":     "NDA申报",
    "Approved":    "已获批",
}

# 风险等级中文映射
RISK_MAP = {
    "High":   "高风险🔴",
    "Medium": "中风险🟡",
    "Low":    "低风险🟢",
}

if not projects:
    st.info("暂无项目数据，请加载演示数据或在【项目管理】页面添加项目。")
else:
    proj_rows = []
    for p in projects:
        budget_val = p.get("total_budget", 0) or 0
        proj_rows.append({
            "项目代码": p.get("code", "—") or "—",
            "项目名称": p.get("name", "—"),
            "研发阶段": PHASE_MAP.get(p.get("phase", ""), p.get("phase", "—") or "—"),
            "治疗领域": p.get("therapeutic_area", "—") or "—",
            "总预算(M)": f"¥{budget_val/1e6:.1f}M",
            "风险等级": RISK_MAP.get(p.get("risk_level", "Medium"), p.get("risk_level", "—")),
        })

    df_proj = pd.DataFrame(proj_rows)

    def _risk_style(val):
        if "🔴" in str(val):
            return "background-color: #FADBD8"
        elif "🟡" in str(val):
            return "background-color: #FEF9E7"
        elif "🟢" in str(val):
            return "background-color: #D5F5E3"
        return ""

    styled_proj = df_proj.style.applymap(_risk_style, subset=["风险等级"])
    st.dataframe(styled_proj, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# 第五节：AI 全局分析按钮
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 🤖 AI 智能分析")

ANALYSIS_STEPS = [
    ("variance",     "🔍 正在分析预算方差..."),
    ("forecast",     "📈 正在生成支出预测..."),
    ("compliance",   "⚖️ 正在检查合规状态..."),
    ("optimization", "💡 正在识别优化机会..."),
    ("risk",         "⚠️ 正在评估研发风险..."),
]

if st.button("🤖 运行全局AI智能分析", use_container_width=False, type="primary"):
    fy_id = st.session_state.fiscal_year_id
    results_ids = []

    progress_bar      = st.progress(0, text="正在启动AI分析流程...")
    status_placeholder = st.empty()

    for i, (atype, msg) in enumerate(ANALYSIS_STEPS):
        status_placeholder.info(f"{msg}（{i + 1}/{len(ANALYSIS_STEPS)}）")
        with st.spinner(msg):
            resp = trigger_analysis(atype, {"fiscal_year_id": fy_id})
            rid  = resp.get("result_id")
            if rid:
                results_ids.append((atype, rid))
        progress_bar.progress(
            (i + 1) / len(ANALYSIS_STEPS),
            text=f"已触发：{msg}",
        )

    progress_bar.progress(1.0, text="所有分析任务已提交，正在轮询结果...")

    if results_ids:
        poll_progress = st.progress(0, text="正在等待分析结果...")
        completed = []
        for i, (atype, rid) in enumerate(results_ids):
            step_label = dict(ANALYSIS_STEPS).get(atype, atype)
            with st.spinner(f"等待 {step_label} 完成..."):
                result = poll_result(rid, max_wait=120)
            completed.append((atype, result))
            poll_progress.progress(
                (i + 1) / len(results_ids),
                text=f"已完成：{step_label}",
            )

        poll_progress.progress(1.0, text="全部分析完成！")
        status_placeholder.success(
            f"全部 {len(ANALYSIS_STEPS)} 项分析已完成。"
            "请前往【AI智能中心】页面查看详细报告。"
        )

        ATYPE_ZH = {
            "variance":     "预算方差分析",
            "forecast":     "支出预测",
            "compliance":   "合规检查",
            "optimization": "优化机会识别",
            "risk":         "研发风险评估",
        }

        with st.expander("📋 查看分析摘要"):
            for atype, result in completed:
                status      = result.get("status", "unknown")
                summary_txt = result.get("summary", "暂无摘要")
                label       = ATYPE_ZH.get(atype, atype)
                if status == "complete":
                    icon = "✅"
                elif status == "error":
                    icon = "❌"
                else:
                    icon = "⏳"
                st.markdown(f"**{icon} {label}**：{summary_txt}")
    else:
        status_placeholder.error("未能触发任何分析任务，请检查后端服务连接。")
