"""
第5页：AI智能分析中心
五类CrewAI分析类型，结果渲染与历史记录。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
from datetime import datetime

import pandas as pd
import streamlit as st

from utils.api_client import (
    get_ai_results,
    get_departments,
    get_projects,
    health_check,
    poll_result,
    trigger_analysis,
)
from utils.charts import (
    forecast_confidence_chart,
    risk_scatter,
)

try:
    st.set_page_config(
        page_title="AI智能分析 · 医药预算AI",
        page_icon="🤖",
        layout="wide",
    )
except Exception:
    pass

if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1

# ---------------------------------------------------------------------------
# 分析类型中文映射
# ---------------------------------------------------------------------------
ANALYSIS_TYPE_CN = {
    "variance":     "方差分析",
    "forecast":     "支出预测",
    "compliance":   "合规审查",
    "optimization": "优化建议",
    "risk":         "风险评估",
}

STATUS_CN = {
    "complete":   "🟢 已完成",
    "processing": "🟡 处理中",
    "error":      "🔴 分析出错",
    "timeout":    "⚫ 超时",
}

# ---------------------------------------------------------------------------
# 通用辅助函数
# ---------------------------------------------------------------------------

def _status_badge(status: str) -> str:
    return STATUS_CN.get(str(status).lower(), f"⚪ {status}")


def _run_analysis_and_show(analysis_type: str, payload: dict, result_container):
    """触发分析、轮询结果并渲染到 result_container。"""
    cn_name = ANALYSIS_TYPE_CN.get(analysis_type, analysis_type)
    with st.spinner(f"正在启动{cn_name}分析..."):
        resp = trigger_analysis(analysis_type, payload)

    rid = resp.get("result_id")
    if not rid:
        result_container.error("分析启动失败，请检查后端日志。")
        return None

    result_container.info(f"分析任务已入队（任务ID: {rid}），等待结果...")

    with st.spinner("🤖 AI智能体分析中，请稍候..."):
        result = poll_result(rid, max_wait=120)

    st.session_state[f"ai_result_{analysis_type}"] = result
    return result


def _parse_result_json(result: dict):
    """解析 result_json 字段（可能为字符串或字典）。"""
    rj = result.get("result_json")
    if rj is None:
        return {}
    if isinstance(rj, dict):
        return rj
    try:
        return json.loads(rj)
    except Exception:
        return {"raw": str(rj)}


def _render_status(result: dict):
    status = result.get("status", "unknown")
    summary = result.get("summary", "")
    if status == "complete":
        st.success(f"分析完成。{summary}")
    elif status == "error":
        st.error(f"分析失败：{summary}")
    elif status == "timeout":
        st.warning("分析超时，AI智能体可能仍在后台运行中。")
    else:
        st.info(f"状态：{status} — {summary}")


def _compliance_score_gauge(score_val: float):
    """显示合规评分仪表盘（0-100）。"""
    if score_val >= 85:
        color = "#27AE60"
        label = "合规状况良好"
    elif score_val >= 70:
        color = "#E67E22"
        label = "存在待改进项"
    else:
        color = "#C0392B"
        label = "合规风险较高"

    st.markdown(f"""
<div style="text-align:center; padding:20px; background:#F4F6F7; border-radius:10px; margin:10px 0;">
  <div style="font-size:56px; font-weight:bold; color:{color}; line-height:1.1;">{score_val:.0f}</div>
  <div style="font-size:18px; color:#566573; margin-top:4px;">合规评分 / 100</div>
  <div style="font-size:14px; font-weight:600; color:{color}; margin-top:8px;">{label}</div>
</div>
""", unsafe_allow_html=True)


def _risk_score_gauge(score_val: float):
    """显示风险评分仪表盘（0-10）。"""
    if score_val <= 3:
        color = "#27AE60"
        label = "整体风险较低"
    elif score_val <= 6:
        color = "#E67E22"
        label = "整体风险中等"
    else:
        color = "#C0392B"
        label = "整体风险较高"

    st.markdown(f"""
<div style="text-align:center; padding:20px; background:#F4F6F7; border-radius:10px; margin:10px 0;">
  <div style="font-size:56px; font-weight:bold; color:{color}; line-height:1.1;">{score_val:.1f}</div>
  <div style="font-size:18px; color:#566573; margin-top:4px;">组合风险评分 / 10</div>
  <div style="font-size:14px; font-weight:600; color:{color}; margin-top:8px;">{label}</div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 页面标题
# ---------------------------------------------------------------------------
st.title("🤖 AI智能分析中心")
st.caption("由千问AI大模型 + CrewAI多智能体协作，提供专业医药财务智能洞察")

if not health_check():
    st.warning("后端服务未连接，请先启动服务器。")
    st.stop()

# ---------------------------------------------------------------------------
# 智能体状态横幅
# ---------------------------------------------------------------------------
st.markdown("---")
agent_cols = st.columns(5)
agents = [
    ("📊", "预算方差分析师",   "千问 qwen-plus"),
    ("📈", "临床试验预测专家", "千问 qwen-plus"),
    ("⚖️", "法规合规监察官",   "千问 qwen-plus"),
    ("💡", "预算优化策略师",   "千问 qwen-plus"),
    ("🎯", "研发风险评估师",   "千问 qwen-plus"),
]
for col, (icon, name, model) in zip(agent_cols, agents):
    with col:
        st.markdown(f"""
<div style="border:1px solid #D5D8DC; border-radius:8px; padding:10px; text-align:center; background:#EBF5FB;">
  <div style="font-size:22px;">{icon}</div>
  <div style="font-size:12px; font-weight:600; color:#1B4F72; margin-top:4px;">{name}</div>
  <div style="font-size:11px; color:#7F8C8D; margin-top:2px;">模型：{model}</div>
  <div style="font-size:11px; color:#27AE60; margin-top:2px;">🟢 就绪</div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 加载基础数据
# ---------------------------------------------------------------------------
@st.cache_data(ttl=60)
def load_refs():
    return get_departments(), get_projects()

with st.spinner("加载基础数据..."):
    departments, projects = load_refs()

dept_options = {d["name"]: d["id"] for d in departments} if departments else {}
project_options = {p["name"]: p["id"] for p in projects} if projects else {}
fy_id = st.session_state.fiscal_year_id

# ---------------------------------------------------------------------------
# 第1节：📊 预算方差分析
# ---------------------------------------------------------------------------
with st.expander("📊 预算方差分析", expanded=False):
    st.markdown("识别各部门与预算类别中存在实质性差异（>5%偏差）的项目，并生成根本原因分析。")

    va_dept = st.selectbox(
        "选择部门",
        ["全公司"] + list(dept_options.keys()),
        key="va_dept",
    )
    va_btn = st.button("🚀 启动分析", key="run_va", type="primary")
    va_result_box = st.empty()

    if va_btn:
        va_payload = {"fiscal_year_id": fy_id}
        if va_dept != "全公司":
            va_payload["department_id"] = dept_options[va_dept]
        result = _run_analysis_and_show("variance", va_payload, va_result_box)
        if result:
            st.session_state["ai_result_variance"] = result

    if "ai_result_variance" in st.session_state:
        r = st.session_state["ai_result_variance"]
        _render_status(r)
        rj = _parse_result_json(r)

        # 整体差异摘要卡
        overall_pct = rj.get("overall_variance_pct", rj.get("variance_pct"))
        if overall_pct is not None:
            try:
                pct_val = float(overall_pct)
                pct_color = "#C0392B" if pct_val > 10 else ("#E67E22" if pct_val > 5 else "#27AE60")
                st.markdown(f"""
<div style="border:2px solid {pct_color}; border-radius:8px; padding:12px; background:#FDFEFE; margin:8px 0;">
  <span style="font-size:14px; color:#566573;">整体预算差异率：</span>
  <span style="font-size:24px; font-weight:bold; color:{pct_color};">{pct_val:.1f}%</span>
</div>
""", unsafe_allow_html=True)
            except (ValueError, TypeError):
                pass

        variances = rj.get("variances", rj.get("variance_items", []))
        if variances:
            st.markdown("**差异明细表**")
            df_var = pd.DataFrame(variances)
            # 尝试重命名标准列
            col_map = {
                "category":       "费用类别",
                "budget_amount":  "预算金额",
                "actual_amount":  "实际支出",
                "variance":       "差异金额",
                "variance_pct":   "差异率",
                "root_cause":     "根本原因",
                "controllable":   "可控性",
            }
            df_var = df_var.rename(columns={k: v for k, v in col_map.items() if k in df_var.columns})
            st.dataframe(df_var, use_container_width=True, hide_index=True)

        concerns = rj.get("top_concerns", rj.get("concerns", rj.get("findings", [])))
        if concerns:
            st.markdown("**重点关注事项**")
            for i, concern in enumerate(concerns[:5]):
                if isinstance(concern, dict):
                    title = concern.get("title", f"问题 {i+1}")
                    detail = concern.get("detail", concern)
                    # 超支>10%用红色
                    pct = concern.get("variance_pct", concern.get("pct", 0)) or 0
                    try:
                        pct_f = float(pct)
                        icon = "🔴" if pct_f > 10 else "🟡"
                    except (ValueError, TypeError):
                        icon = "🟡"
                    st.info(f"{icon} **{title}**：{detail}")
                else:
                    st.info(f"🟡 {concern}")

        # CFO叙述
        narrative = rj.get("cfo_narrative", rj.get("narrative", rj.get("summary_narrative")))
        if narrative:
            st.markdown("**CFO财务叙述**")
            st.markdown(f"> {narrative}")

        if not variances and not concerns and rj and "raw" not in rj:
            st.json(rj)

# ---------------------------------------------------------------------------
# 第2节：📈 支出预测
# ---------------------------------------------------------------------------
with st.expander("📈 支出预测", expanded=False):
    st.markdown("基于历史支出规律、管线里程碑及季节性因素，预测本财年剩余月份的支出走势。")

    fc_col1, fc_col2 = st.columns(2)
    with fc_col1:
        fc_proj = st.selectbox(
            "选择项目",
            ["全组合"] + list(project_options.keys()),
            key="fc_proj",
        )
    with fc_col2:
        fc_months = st.slider("预测月数", 1, 6, 3, key="fc_months")

    fc_btn = st.button("🚀 启动预测", key="run_fc", type="primary")
    fc_result_box = st.empty()

    if fc_btn:
        fc_payload = {"fiscal_year_id": fy_id, "forecast_months": fc_months}
        if fc_proj != "全组合":
            fc_payload["project_id"] = project_options[fc_proj]
        result = _run_analysis_and_show("forecast", fc_payload, fc_result_box)
        if result:
            st.session_state["ai_result_forecast"] = result

    if "ai_result_forecast" in st.session_state:
        r = st.session_state["ai_result_forecast"]
        _render_status(r)
        rj = _parse_result_json(r)

        will_overspend = rj.get("will_overspend", rj.get("overspend_risk", False))
        if will_overspend:
            overspend_pct = rj.get("projected_overspend_pct", "?")
            st.error(
                f"**预算超支预警**：预测结果显示存在预算突破风险。"
                f"预计超支比例：{overspend_pct}%"
            )
        else:
            st.success("预测结果显示本期支出将控制在预算范围内。")

        if rj.get("monthly_forecast"):
            fig_fc = forecast_confidence_chart(rj)
            fig_fc.update_layout(
                title="月度支出预测（含置信区间）",
                xaxis_title="月份",
                yaxis_title="预测金额（元）",
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
            )
            st.plotly_chart(fig_fc, use_container_width=True)
        elif rj and "raw" not in rj:
            st.json(rj)

# ---------------------------------------------------------------------------
# 第3节：⚖️ 合规审查
# ---------------------------------------------------------------------------
with st.expander("⚖️ 合规审查", expanded=False):
    st.markdown("依据PDUFA费用计划、阳光法案阈值、FDA/EMA法规要求及内部控制标准，审查交易与预算变动合规性。")

    ca_scope_cn = st.selectbox(
        "审查范围",
        ["全公司", "仅研发", "临床试验", "商业化"],
        key="ca_scope",
    )
    ca_scope_en_map = {"全公司": "Full Company", "仅研发": "R&D Only", "临床试验": "Clinical Trials", "商业化": "Commercial"}

    ca_btn = st.button("🚀 启动审查", key="run_ca", type="primary")
    ca_result_box = st.empty()

    if ca_btn:
        ca_payload = {"fiscal_year_id": fy_id, "scope": ca_scope_en_map.get(ca_scope_cn, ca_scope_cn)}
        result = _run_analysis_and_show("compliance", ca_payload, ca_result_box)
        if result:
            st.session_state["ai_result_compliance"] = result

    if "ai_result_compliance" in st.session_state:
        r = st.session_state["ai_result_compliance"]
        _render_status(r)
        rj = _parse_result_json(r)

        # 合规评分仪表盘
        score = rj.get("compliance_score", rj.get("score"))
        if score is not None:
            try:
                _compliance_score_gauge(float(score))
            except (ValueError, TypeError):
                pass

        flags = rj.get("flags", rj.get("compliance_flags", rj.get("findings", [])))
        if flags:
            st.markdown("**合规问题清单**")
            flags_data = []
            for f in flags:
                if isinstance(f, dict):
                    flags_data.append(f)
                else:
                    flags_data.append({"说明": str(f), "严重程度": "中"})

            df_flags = pd.DataFrame(flags_data)
            # 重命名标准列
            col_map_flags = {
                "severity":        "严重程度",
                "category":        "类别",
                "description":     "说明",
                "remediation":     "整改要求",
                "deadline":        "截止日期",
            }
            df_flags = df_flags.rename(columns={k: v for k, v in col_map_flags.items() if k in df_flags.columns})

            SEV_CN_MAP = {"Critical": "严重", "High": "高", "Medium": "中", "Low": "低"}
            if "严重程度" in df_flags.columns:
                df_flags["严重程度"] = df_flags["严重程度"].apply(lambda v: SEV_CN_MAP.get(str(v), str(v)))

            SEV_COLORS = {"严重": "background-color: #FADBD8", "高": "background-color: #FDEBD0",
                          "中": "background-color: #FEF9E7", "低": "background-color: #D5F5E3"}

            def _flag_sev_style(val):
                return SEV_COLORS.get(str(val), "")

            if "严重程度" in df_flags.columns:
                styled_flags = df_flags.style.applymap(_flag_sev_style, subset=["严重程度"])
            else:
                styled_flags = df_flags.style
            st.dataframe(styled_flags, use_container_width=True, hide_index=True)
        elif not flags and rj and "raw" not in rj:
            st.json(rj)

# ---------------------------------------------------------------------------
# 第4节：💡 预算优化建议
# ---------------------------------------------------------------------------
with st.expander("💡 预算优化建议", expanded=False):
    st.markdown("识别预算重新分配机会、成本节约举措及全组合范围内的效率提升空间。")

    bo_fy = st.selectbox(
        "目标财年",
        [1, 2, 3],
        format_func=lambda x: {1: "FY2024", 2: "FY2025", 3: "FY2026"}[x],
        index=fy_id - 1,
        key="bo_fy",
    )
    bo_btn = st.button("🚀 启动分析", key="run_bo", type="primary")
    bo_result_box = st.empty()

    if bo_btn:
        bo_payload = {"fiscal_year_id": bo_fy}
        result = _run_analysis_and_show("optimization", bo_payload, bo_result_box)
        if result:
            st.session_state["ai_result_optimization"] = result

    if "ai_result_optimization" in st.session_state:
        r = st.session_state["ai_result_optimization"]
        _render_status(r)
        rj = _parse_result_json(r)

        # 总节省金额卡片
        total_savings = rj.get("total_savings", rj.get("total_savings_usd"))
        if total_savings is not None:
            try:
                sv = float(total_savings)
                st.markdown(f"""
<div style="border:2px solid #27AE60; border-radius:10px; padding:16px; background:#D5F5E3; margin:8px 0; text-align:center;">
  <div style="font-size:14px; color:#1E8449;">预计可节省总金额</div>
  <div style="font-size:36px; font-weight:bold; color:#1E8449;">¥{sv/1e6:.1f}M</div>
</div>
""", unsafe_allow_html=True)
            except (ValueError, TypeError):
                pass

        opportunities = rj.get(
            "opportunities",
            rj.get("optimization_opportunities", rj.get("recommendations", [])),
        )

        if opportunities:
            st.markdown("**优化机会明细**")
            opp_cols = st.columns(min(3, len(opportunities)))
            EFFORT_CN = {"Low": "低", "Medium": "中", "High": "高"}
            for i, opp in enumerate(opportunities[:6]):
                col_idx = i % 3
                with opp_cols[col_idx]:
                    if isinstance(opp, dict):
                        savings = opp.get("savings", opp.get("savings_usd", opp.get("estimated_savings", "?")))
                        effort = opp.get("effort", opp.get("implementation_effort", "Medium"))
                        timeline = opp.get("timeline", opp.get("timeframe", "3-6个月"))
                        title = opp.get("title", opp.get("name", f"机会 {i+1}"))
                        desc = opp.get("description", opp.get("detail", ""))
                        category = opp.get("category", opp.get("cost_type", ""))
                        effort_cn = EFFORT_CN.get(str(effort), str(effort))
                        effort_color = {"Low": "#27AE60", "Medium": "#E67E22", "High": "#C0392B"}.get(
                            str(effort), "#566573"
                        )
                        if isinstance(savings, (int, float)) and savings:
                            savings_str = f"¥{float(savings)/1e6:.1f}M"
                        else:
                            savings_str = str(savings)
                        st.markdown(f"""
<div style="border:1px solid #D5D8DC; border-radius:8px; padding:12px; margin:4px 0; background:#FDFEFE;">
  <div style="font-size:11px; color:#7F8C8D; margin-bottom:4px;">{category}</div>
  <h5 style="color:#1B4F72; margin:0 0 6px 0;">{title}</h5>
  <p style="font-size:12px; color:#566573; margin:2px 0;">{str(desc)[:120]}</p>
  <p style="margin:4px 0;"><b>预计节省：</b><span style="color:#27AE60; font-weight:600;">{savings_str}</span></p>
  <p style="margin:2px 0; font-size:12px;">
    实施难度：<span style="color:{effort_color}; font-weight:600;">{effort_cn}</span> ·
    时间周期：{timeline}
  </p>
</div>
""", unsafe_allow_html=True)
                    else:
                        st.info(str(opp))
        elif rj and "raw" not in rj:
            st.json(rj)

# ---------------------------------------------------------------------------
# 第5节：🎯 研发风险评估
# ---------------------------------------------------------------------------
with st.expander("🎯 研发风险评估", expanded=False):
    st.markdown("对项目组合的财务、运营、法规及临床风险进行概率-影响评分。")

    ra_col1, ra_col2 = st.columns(2)
    with ra_col1:
        ra_scope_type_cn = st.radio(
            "评估范围",
            ["全组合", "单项目"],
            key="ra_scope_type",
            horizontal=True,
        )
    with ra_col2:
        ra_project = None
        if ra_scope_type_cn == "单项目":
            if project_options:
                ra_proj_name = st.selectbox("选择项目", list(project_options.keys()), key="ra_proj")
                ra_project = project_options.get(ra_proj_name)
            else:
                st.info("暂无项目数据。")

    ra_btn = st.button("🚀 启动评估", key="run_ra", type="primary")
    ra_result_box = st.empty()

    if ra_btn:
        ra_payload = {"fiscal_year_id": fy_id}
        ra_scope_en = "Portfolio" if ra_scope_type_cn == "全组合" else "Single Project"
        if ra_scope_type_cn == "单项目" and ra_project:
            ra_payload["project_id"] = ra_project
        result = _run_analysis_and_show("risk", ra_payload, ra_result_box)
        if result:
            st.session_state["ai_result_risk"] = result

    if "ai_result_risk" in st.session_state:
        r = st.session_state["ai_result_risk"]
        _render_status(r)
        rj = _parse_result_json(r)

        # 组合风险评分仪表盘
        portfolio_score = rj.get("portfolio_risk_score", rj.get("overall_risk_score"))
        if portfolio_score is not None:
            try:
                _risk_score_gauge(float(portfolio_score))
            except (ValueError, TypeError):
                pass

        # 风险散点图
        risk_items = rj.get("risks", rj.get("risk_items", []))
        if risk_items:
            fig_risk = risk_scatter(rj)
            fig_risk.update_layout(
                title="风险矩阵：发生概率 vs 影响程度",
                xaxis_title="发生概率",
                yaxis_title="影响程度",
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
            )
            st.plotly_chart(fig_risk, use_container_width=True)

        # 风险登记册表格
        register = rj.get("risk_register", risk_items)
        if register:
            st.markdown("**风险登记册**")
            rr_rows = []
            for item in register:
                if isinstance(item, dict):
                    rr_rows.append(item)
                else:
                    rr_rows.append({"说明": str(item)})
            df_rr = pd.DataFrame(rr_rows)
            # 重命名标准列
            col_map_rr = {
                "project":      "项目",
                "phase":        "阶段",
                "probability":  "成功概率",
                "budget_at_risk": "风险金额",
                "recommendation": "建议",
                "risk_level":   "风险等级",
                "description":  "风险描述",
            }
            df_rr = df_rr.rename(columns={k: v for k, v in col_map_rr.items() if k in df_rr.columns})

            RISK_REC_COLORS = {
                "Mitigate": "background-color: #FDEBD0",
                "Accept":   "background-color: #D5F5E3",
                "Transfer": "background-color: #D6EAF8",
                "Avoid":    "background-color: #FADBD8",
            }
            rec_col = next(
                (c for c in ["建议", "recommendation", "action", "mitigation_strategy"] if c in df_rr.columns),
                None,
            )
            if rec_col:
                def _rec_style(val):
                    return RISK_REC_COLORS.get(str(val), "")
                styled_rr = df_rr.style.applymap(_rec_style, subset=[rec_col])
            else:
                styled_rr = df_rr.style
            st.dataframe(styled_rr, use_container_width=True, hide_index=True)
        elif not risk_items and rj and "raw" not in rj:
            st.json(rj)

# ---------------------------------------------------------------------------
# 历史分析记录
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 📋 历史分析记录")
st.caption("本财年内所有已执行的AI分析任务")

@st.cache_data(ttl=30)
def load_ai_history():
    return get_ai_results()

hist_col1, hist_col2 = st.columns([2, 1])
with hist_col2:
    if st.button("🔄 刷新记录"):
        st.cache_data.clear()

with st.spinner("加载分析历史..."):
    history = load_ai_history()

if not history:
    st.info("暂无分析历史记录，请在上方启动分析任务。")
else:
    hist_rows = []
    for h in history:
        hist_rows.append({
            "任务ID":   h.get("id"),
            "分析类型": ANALYSIS_TYPE_CN.get(h.get("analysis_type", ""), h.get("analysis_type", "—")),
            "分析范围": f"{h.get('scope_type', '')} / {h.get('scope_id', '')}",
            "状态":     _status_badge(h.get("status", "")),
            "摘要":     (h.get("summary", "") or "")[:100],
            "分析时间": h.get("created_at", "")[:16] if h.get("created_at") else "",
            "触发人":   h.get("triggered_by", "—"),
        })

    df_hist = pd.DataFrame(hist_rows)
    st.dataframe(df_hist, use_container_width=True, hide_index=True)

    # 按行下载JSON
    st.markdown("#### 下载分析结果")
    dl_candidates = [h for h in history if h.get("result_json")]
    if dl_candidates:
        for h in dl_candidates[:10]:
            h_id = h.get("id")
            h_type = ANALYSIS_TYPE_CN.get(h.get("analysis_type", ""), h.get("analysis_type", ""))
            h_time = (h.get("created_at", "")[:16] if h.get("created_at") else "")
            rj_raw = h.get("result_json")
            if rj_raw:
                json_str = json.dumps(rj_raw, indent=2, ensure_ascii=False) \
                    if isinstance(rj_raw, (dict, list)) else str(rj_raw)
                st.download_button(
                    label=f"📥下载  #{h_id} {h_type} {h_time}",
                    data=json_str,
                    file_name=f"analysis_{h_id}_{h.get('analysis_type','result')}.json",
                    mime="application/json",
                    key=f"dl_hist_{h_id}",
                )
    else:
        st.info("暂无已完成且含结果数据的分析记录。")
