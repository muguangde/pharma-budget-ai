"""
第4页：研发项目管道
甘特图、项目卡片网格、新增项目表单、支出明细。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date

import pandas as pd
import streamlit as st

from utils.api_client import (
    create_project,
    get_departments,
    get_project_spend,
    get_projects,
    health_check,
)
from utils.charts import pipeline_gantt

try:
    st.set_page_config(
        page_title="研发项目 · 医药预算AI",
        page_icon="🔬",
        layout="wide",
    )
except Exception:
    pass

if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1

# ---------------------------------------------------------------------------
# 颜色映射
# ---------------------------------------------------------------------------
PHASE_COLORS = {
    "Preclinical":   ("#8E44AD", "#F5EEF8"),
    "Phase I":       ("#1B4F72", "#EBF5FB"),
    "Phase II":      ("#2980B9", "#D6EAF8"),
    "Phase III":     ("#1A8A34", "#D5F5E3"),
    "NDA/BLA":       ("#E67E22", "#FDEBD0"),
    "Approved":      ("#27AE60", "#D5F5E3"),
    "Discontinued":  ("#7F8C8D", "#F2F3F4"),
}

# 研发阶段中文映射
PHASE_CN = {
    "Preclinical": "临床前",
    "Phase I":     "一期临床",
    "Phase II":    "二期临床",
    "Phase III":   "三期临床",
    "NDA/BLA":     "NDA申报",
    "Approved":    "已获批",
    "Discontinued":"已终止",
}

RISK_COLORS = {
    "High":   ("#FADBD8", "#C0392B"),
    "Medium": ("#FEF9E7", "#D4AC0D"),
    "Low":    ("#D5F5E3", "#1E8449"),
}

RISK_CN = {
    "High":   "🔴高风险",
    "Medium": "🟡中风险",
    "Low":    "🟢低风险",
}

STATUS_CN = {
    "Active":       "进行中",
    "On Hold":      "已暂停",
    "Completed":    "已完成",
    "Cancelled":    "已取消",
    "Discontinued": "已终止",
}

STATUS_COLORS = {
    "Active":       "#27AE60",
    "On Hold":      "#E67E22",
    "Completed":    "#2980B9",
    "Cancelled":    "#7F8C8D",
    "Discontinued": "#C0392B",
}

# 治疗领域中文映射
TA_CN = {
    "Oncology":           "肿瘤学",
    "Cardiovascular":     "心血管",
    "Neurology":          "神经科",
    "Immunology":         "免疫学",
    "Rare Disease":       "罕见病",
    "Infectious Disease": "感染病",
    "Metabolic":          "代谢病",
    "Other":              "其他",
}

# ---------------------------------------------------------------------------
st.title("🔬 研发项目管道")
st.caption("管理临床试验及研发项目的预算执行与风险状态")

if not health_check():
    st.warning("后端服务未连接，请先启动服务器。")
    st.stop()

# ---------------------------------------------------------------------------
# 加载数据
# ---------------------------------------------------------------------------
@st.cache_data(ttl=30)
def load_projects_and_depts():
    projects = get_projects()
    departments = get_departments()
    return projects, departments

with st.spinner("加载中，请稍候..."):
    projects, departments = load_projects_and_depts()

dept_id_to_name = {d["id"]: d["name"] for d in departments} if departments else {}
dept_options = {d["name"]: d["id"] for d in departments} if departments else {}

# ---------------------------------------------------------------------------
# 筛选条件
# ---------------------------------------------------------------------------
st.markdown("### 筛选条件")
pf1, pf2, pf3 = st.columns(3)

PHASES_CN_OPTIONS = ["全部", "临床前", "一期临床", "二期临床", "三期临床", "NDA申报", "已获批", "已终止"]
PHASES_CN_TO_EN = {v: k for k, v in PHASE_CN.items()}
PHASES_CN_TO_EN["全部"] = "All"

RISK_CN_OPTIONS = ["全部", "高", "中", "低"]
RISK_CN_TO_EN = {"全部": "All", "高": "High", "中": "Medium", "低": "Low"}

STATUS_CN_OPTIONS = ["全部", "进行中", "已暂停"]
STATUS_CN_TO_EN = {"全部": "All", "进行中": "Active", "已暂停": "On Hold",
                   "已完成": "Completed", "已取消": "Cancelled", "已终止": "Discontinued"}

with pf1:
    phase_filter_cn = st.selectbox("研发阶段", PHASES_CN_OPTIONS)
with pf2:
    risk_filter_cn = st.selectbox("风险等级", RISK_CN_OPTIONS)
with pf3:
    status_filter_cn = st.selectbox("状态", STATUS_CN_OPTIONS)

phase_filter = PHASES_CN_TO_EN.get(phase_filter_cn, "All")
risk_filter = RISK_CN_TO_EN.get(risk_filter_cn, "All")
status_filter = STATUS_CN_TO_EN.get(status_filter_cn, "All")

# 应用筛选
filtered_projects = list(projects or [])
if phase_filter != "All":
    filtered_projects = [p for p in filtered_projects if p.get("phase") == phase_filter]
if status_filter != "All":
    filtered_projects = [p for p in filtered_projects if p.get("status") == status_filter]
if risk_filter != "All":
    filtered_projects = [p for p in filtered_projects if p.get("risk_level") == risk_filter]

# ---------------------------------------------------------------------------
# 甘特图 — 项目时间轴
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 项目时间轴")

if filtered_projects:
    # 为甘特图注入中文标签
    gantt_projects = []
    for p in filtered_projects:
        gp = dict(p)
        gp["_display_name"] = f"{p.get('code', '')} {PHASE_CN.get(p.get('phase', ''), p.get('phase', ''))}"
        gantt_projects.append(gp)
    fig_gantt = pipeline_gantt(filtered_projects)
    # 更新坐标轴中文
    fig_gantt.update_layout(
        title="项目开发时间轴",
        xaxis_title="时间轴",
        yaxis_title="项目名称",
        font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
    )
    st.plotly_chart(fig_gantt, use_container_width=True)
else:
    st.info("暂无符合筛选条件的项目数据。")

# ---------------------------------------------------------------------------
# 项目卡片网格（每行3列）
# ---------------------------------------------------------------------------
st.divider()
st.markdown(f"### 项目卡片（共 {len(filtered_projects)} 个项目）")

if not filtered_projects:
    st.info("暂无数据，请调整筛选条件。")
else:
    for row_start in range(0, len(filtered_projects), 3):
        row_projects = filtered_projects[row_start:row_start + 3]
        cols = st.columns(3)

        for col, proj in zip(cols, row_projects):
            with col:
                proj_id = proj.get("id", 0)
                name = proj.get("name") or "未命名项目"
                code = proj.get("code") or ""
                phase = proj.get("phase") or "Unknown"
                phase_label = PHASE_CN.get(phase, phase)
                ta_raw = proj.get("therapeutic_area") or "—"
                ta_label = TA_CN.get(ta_raw, ta_raw)
                risk = proj.get("risk_level") or "Medium"
                risk_label = RISK_CN.get(risk, risk)
                status = proj.get("status") or "Active"
                status_label = STATUS_CN.get(status, status)
                total_budget = proj.get("total_budget") or 0
                dept_id = proj.get("department_id")
                dept_name = dept_id_to_name.get(dept_id, "—")

                phase_text_color, phase_bg_color = PHASE_COLORS.get(phase, ("#1B4F72", "#EBF5FB"))
                risk_bg, risk_text = RISK_COLORS.get(risk, ("#FEF9E7", "#D4AC0D"))
                status_color = STATUS_COLORS.get(status, "#7F8C8D")
                border_color = {"High": "#C0392B", "Medium": "#E67E22", "Low": "#27AE60"}.get(risk, "#BDC3C7")

                budget_str = f"¥{total_budget/1e6:.1f}M" if total_budget else "待定"

                st.markdown(f"""
<div style="
    border: 2px solid {border_color};
    border-radius: 10px;
    padding: 14px;
    margin-bottom: 8px;
    background: #FDFEFE;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
">
  <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
    <span style="
        background:{phase_bg_color}; color:{phase_text_color};
        padding:2px 8px; border-radius:10px; font-size:11px; font-weight:600;
    ">{phase_label}</span>
    <span style="
        background:{risk_bg}; color:{risk_text};
        padding:2px 8px; border-radius:10px; font-size:11px; font-weight:600;
    ">{risk_label}</span>
  </div>
  <h4 style="margin:0 0 4px 0; color:#1B4F72; font-size:14px;"><b>{code}</b> | {name}</h4>
  <p style="margin:2px 0; font-size:12px; color:#566573;">
    <b>治疗领域：</b>{ta_label}
  </p>
  <p style="margin:2px 0; font-size:12px; color:#566573;">
    <b>所属部门：</b>{dept_name}
  </p>
  <p style="margin:4px 0; font-size:12px;">
    <span style="color:{status_color}; font-weight:600;">⬤ {status_label}</span>
  </p>
  <p style="margin:4px 0; font-size:13px; font-weight:600; color:#1B4F72;">
    总预算：{budget_str}
  </p>
</div>
""", unsafe_allow_html=True)

                # 预算执行进度条
                if total_budget and total_budget > 0:
                    # 从支出明细获取实际花费；先用阶段估算值作占位
                    phase_progress = {
                        "Preclinical": 0.10, "Phase I": 0.25, "Phase II": 0.45,
                        "Phase III": 0.70, "NDA/BLA": 0.90, "Approved": 1.0,
                    }
                    prog_val = phase_progress.get(phase, 0.5)
                    st.progress(prog_val, text=f"预算执行约 {prog_val*100:.0f}%")

                # 支出明细展开
                with st.expander("查看支出明细", expanded=False):
                    with st.spinner("加载中..."):
                        spend_data = get_project_spend(proj_id)

                    if spend_data:
                        spend_df = pd.DataFrame(spend_data)
                        # 列名汉化
                        col_map = {
                            "category": "费用类别",
                            "total_spent": "已支出金额",
                            "transaction_count": "交易笔数",
                        }
                        spend_df = spend_df.rename(columns={k: v for k, v in col_map.items() if k in spend_df.columns})
                        if "已支出金额" in spend_df.columns:
                            spend_df["已支出金额"] = spend_df["已支出金额"].apply(
                                lambda x: f"¥{x:,.0f}" if x is not None else "—"
                            )
                        st.dataframe(spend_df, use_container_width=True, hide_index=True)
                        total_spend = sum(s.get("total_spent", 0) or 0 for s in spend_data)
                        st.caption(f"项目累计支出：**¥{total_spend:,.0f}**")
                    else:
                        st.info("暂无交易记录。")

# ---------------------------------------------------------------------------
# 新增研发项目表单
# ---------------------------------------------------------------------------
st.divider()
with st.expander("➕ 新增研发项目"):
    if not departments:
        st.warning("暂无部门数据，请先通过API添加部门。")
    else:
        with st.form("add_project_form"):
            st.markdown("#### 填写项目基本信息")
            ap1, ap2 = st.columns(2)

            PHASES_FORM_CN = ["临床前", "一期临床", "二期临床", "三期临床", "NDA申报", "已获批"]
            PHASES_FORM_EN = ["Preclinical", "Phase I", "Phase II", "Phase III", "NDA/BLA", "Approved"]
            PHASES_FORM_MAP = dict(zip(PHASES_FORM_CN, PHASES_FORM_EN))

            TAS_CN = ["肿瘤学", "心血管", "神经科", "免疫学", "罕见病", "感染病", "代谢病", "其他"]
            TAS_EN = ["Oncology", "Cardiovascular", "Neurology", "Immunology",
                      "Rare Disease", "Infectious Disease", "Metabolic", "Other"]
            TAS_MAP = dict(zip(TAS_CN, TAS_EN))

            RISK_FORM_CN = ["低", "中", "高"]
            RISK_FORM_EN = ["Low", "Medium", "High"]
            RISK_FORM_MAP = dict(zip(RISK_FORM_CN, RISK_FORM_EN))

            STATUS_FORM_CN = ["进行中", "已暂停", "已完成", "已取消"]
            STATUS_FORM_EN = ["Active", "On Hold", "Completed", "Cancelled"]
            STATUS_FORM_MAP = dict(zip(STATUS_FORM_CN, STATUS_FORM_EN))

            with ap1:
                form_name  = st.text_input("项目名称 *")
                form_code  = st.text_input("项目代码（如 OMC-001）")
                form_dept  = st.selectbox("所属部门 *", list(dept_options.keys()))
                form_phase = st.selectbox("研发阶段", PHASES_FORM_CN)
                form_ta    = st.selectbox("治疗领域", TAS_CN)

            with ap2:
                form_risk   = st.selectbox("风险等级", RISK_FORM_CN, index=1)
                form_status = st.selectbox("当前状态", STATUS_FORM_CN)
                form_start  = st.date_input("开始日期", value=date.today())
                form_end    = st.date_input("预计结束日期")
                form_budget = st.number_input(
                    "总预算（万元）",
                    min_value=0.0,
                    step=100.0,
                    format="%.2f",
                )

            sub_proj = st.form_submit_button("✅ 提交", type="primary")

            if sub_proj:
                if not form_name:
                    st.error("项目名称为必填项。")
                elif not dept_options:
                    st.error("暂无可用部门数据。")
                else:
                    # 万元 → 元
                    budget_yuan = form_budget * 10000 if form_budget else None
                    payload = {
                        "name":              form_name,
                        "code":              form_code or None,
                        "department_id":     dept_options[form_dept],
                        "phase":             PHASES_FORM_MAP[form_phase],
                        "therapeutic_area":  TAS_MAP[form_ta],
                        "start_date":        str(form_start),
                        "expected_end_date": str(form_end),
                        "total_budget":      budget_yuan,
                        "status":            STATUS_FORM_MAP[form_status],
                        "risk_level":        RISK_FORM_MAP[form_risk],
                    }
                    with st.spinner("正在提交..."):
                        result = create_project(payload)
                    if result.get("id"):
                        st.success(f"项目创建成功（ID: {result['id']}）")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error("项目创建失败，请检查后端日志。")
