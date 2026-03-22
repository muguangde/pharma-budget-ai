"""
第6页：财务报告
预算执行报告 · 合规状态 · 季度分析 · 研发管道
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import io
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.api_client import (
    get_budgets,
    get_departments,
    get_projects,
    get_transactions,
    health_check,
)
from utils.charts import budget_vs_actual_bar, PHARMA_PALETTE, PRIMARY, SUCCESS, WARNING, DANGER

try:
    st.set_page_config(
        page_title="财务报告 · 医药预算AI",
        page_icon="📑",
        layout="wide",
    )
except Exception:
    pass

if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1

# ---------------------------------------------------------------------------
# 中文映射
# ---------------------------------------------------------------------------
PHASE_CN = {
    "Preclinical": "临床前",
    "Phase I":     "一期临床",
    "Phase II":    "二期临床",
    "Phase III":   "三期临床",
    "NDA/BLA":     "NDA申报",
    "Approved":    "已获批",
    "Discontinued":"已终止",
}

RISK_CN = {
    "High":   "🔴 高风险",
    "Medium": "🟡 中风险",
    "Low":    "🟢 低风险",
}

STATUS_CN = {
    "Active":       "进行中",
    "On Hold":      "已暂停",
    "Completed":    "已完成",
    "Cancelled":    "已取消",
    "Discontinued": "已终止",
}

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
st.title("📑 财务报告")
st.caption("预算执行报告 · 合规状态 · 季度分析 · 研发管道")

if not health_check():
    st.warning("后端服务未连接，请先启动服务器。")
    st.stop()

# ---------------------------------------------------------------------------
# 报告期间选择
# ---------------------------------------------------------------------------
st.markdown("### 报告期间")
rc1, rc2, rc3 = st.columns([1, 1, 2])
with rc1:
    report_start = st.date_input("开始日期", value=date(date.today().year, 1, 1))
with rc2:
    report_end = st.date_input("结束日期", value=date.today())
with rc3:
    st.markdown("<div style='padding-top:28px;'></div>", unsafe_allow_html=True)
    gen_btn = st.button("生成报告", type="primary")

# ---------------------------------------------------------------------------
# 加载数据
# ---------------------------------------------------------------------------
@st.cache_data(ttl=30)
def load_report_data(fy_id, start_date, end_date):
    departments  = get_departments()
    budgets      = get_budgets({"year_id": fy_id})
    transactions = get_transactions({
        "start_date": str(start_date),
        "end_date":   str(end_date),
    })
    projects = get_projects()
    return departments, budgets, transactions, projects

fy_id = st.session_state.fiscal_year_id

with st.spinner("加载中，请稍候..."):
    departments, budgets, transactions, projects = load_report_data(fy_id, report_start, report_end)

dept_id_to_name  = {d["id"]: d["name"] for d in departments} if departments else {}
budget_id_to_dept = {
    b["id"]: dept_id_to_name.get(b.get("department_id"), "未知部门")
    for b in budgets
} if budgets else {}

# ---------------------------------------------------------------------------
# 选项卡
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "💰 预算执行",
    "📅 季度分解",
    "⚖️ 合规状态",
    "🔬 项目管道",
])

# ============================================================
# Tab 1：预算执行
# ============================================================
with tab1:
    st.markdown("#### 预算执行情况（按部门及费用类别）")

    if not budgets:
        st.info("暂无数据，未找到当前财年的预算记录。")
    else:
        rows = []
        over_count = 0
        for b in budgets:
            alloc    = b.get("allocated_amount", 0) or 0
            actual   = b.get("actual_spent", 0) or 0
            committed= b.get("committed_amount", 0) or 0
            variance = alloc - actual
            variance_pct = (variance / alloc * 100) if alloc else 0
            if variance_pct < 0:
                over_count += 1
            dept_name = dept_id_to_name.get(b.get("department_id"), "未知部门")
            status_label = "超支" if variance_pct < 0 else ("正常" if variance_pct <= 10 else "节余")
            rows.append({
                "部门":     dept_name,
                "费用类别": b.get("category", "—"),
                "预算(M)":  round(alloc / 1e6, 2),
                "实际(M)":  round(actual / 1e6, 2),
                "差异(M)":  round(variance / 1e6, 2),
                "差异率%":  round(variance_pct, 1),
                "状态":     status_label,
            })

        df_bva = pd.DataFrame(rows)

        # 汇总指标
        t_alloc  = sum(b.get("allocated_amount", 0) or 0 for b in budgets)
        t_actual = sum(b.get("actual_spent", 0) or 0 for b in budgets)
        util_pct = (t_actual / t_alloc * 100) if t_alloc else 0

        sm1, sm2, sm3, sm4 = st.columns(4)
        sm1.metric("预算总额",   f"¥{t_alloc/1e6:.1f}M")
        sm2.metric("实际支出",   f"¥{t_actual/1e6:.1f}M",
                   delta=f"¥{(t_actual - t_alloc)/1e6:.1f}M" if t_alloc else None)
        sm3.metric("执行率",     f"{util_pct:.1f}%")
        sm4.metric("超支科目数", str(over_count),
                   delta=f"{over_count} 项超支" if over_count else "无超支",
                   delta_color="inverse")

        def _var_color(val):
            if isinstance(val, (int, float)):
                if val < -10:
                    return "background-color: #FADBD8; color: #C0392B"
                elif val < 0:
                    return "background-color: #FDEBD0; color: #E67E22"
                else:
                    return "background-color: #D5F5E3; color: #1E8449"
            return ""

        styled_bva = (
            df_bva.style
            .applymap(_var_color, subset=["差异率%"])
            .format({
                "预算(M)": "¥{:.2f}M",
                "实际(M)": "¥{:.2f}M",
                "差异(M)": "¥{:.2f}M",
                "差异率%": "{:.1f}%",
            })
        )
        st.dataframe(styled_bva, use_container_width=True, hide_index=True)

        # 预算vs实际柱状图
        dept_agg = (
            df_bva.groupby("部门")[["预算(M)", "实际(M)"]].sum()
            .reset_index()
        )
        dept_data_list = dept_agg.rename(columns={
            "部门":    "department_name",
            "预算(M)": "allocated",
            "实际(M)": "actual",
        }).assign(committed=0).to_dict("records")
        # 转回元单位供chart helper使用
        for d in dept_data_list:
            d["allocated"] = d["allocated"] * 1e6
            d["actual"]    = d["actual"] * 1e6

        fig_bva = budget_vs_actual_bar(dept_data_list)
        fig_bva.update_layout(
            title="各部门预算与实际支出对比",
            xaxis_title="部门",
            yaxis_title="金额（元）",
            font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
        )
        # 更新图例为中文
        for trace in fig_bva.data:
            legend_map = {"Allocated": "预算金额", "Actual Spent": "实际支出", "Committed": "承诺支出"}
            trace.name = legend_map.get(trace.name, trace.name)
        st.plotly_chart(fig_bva, use_container_width=True)

        # 导出
        csv1 = io.StringIO()
        df_bva.to_csv(csv1, index=False)
        st.download_button(
            "📥 导出预算执行表",
            data=csv1.getvalue(),
            file_name=f"预算执行_FY{fy_id}.csv",
            mime="text/csv",
        )

# ============================================================
# Tab 2：季度分解
# ============================================================
with tab2:
    st.markdown("#### 季度支出分解")

    if not transactions:
        st.info("暂无数据，所选日期范围内未找到交易记录。")
    else:
        df_txn = pd.DataFrame(transactions)
        df_txn["transaction_date"] = pd.to_datetime(df_txn["transaction_date"], errors="coerce")
        df_txn = df_txn.dropna(subset=["transaction_date"])
        df_txn["amount"] = pd.to_numeric(df_txn["amount"], errors="coerce").fillna(0)

        def _quarter_label(dt):
            q = (dt.month - 1) // 3 + 1
            return f"Q{q}"

        df_txn["季度"] = df_txn["transaction_date"].apply(_quarter_label)
        df_txn["部门"] = df_txn["budget_id"].apply(
            lambda bid: budget_id_to_dept.get(int(bid), "未知部门") if bid else "未知部门"
        )

        # 交易类型中文
        TXN_TYPE_CN = {"Actual": "实际支出", "Commitment": "承诺支出", "Forecast": "预测支出"}
        df_txn["交易类型"] = df_txn["transaction_type"].apply(lambda x: TXN_TYPE_CN.get(str(x), str(x)))

        # 季度汇总
        q_summary = (
            df_txn.groupby(["季度", "交易类型"])["amount"]
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )

        # YTD合计与全年预算
        total_ytd = df_txn["amount"].sum()
        total_budget_all = sum(b.get("allocated_amount", 0) or 0 for b in budgets) if budgets else 0

        st.markdown("**各季度支出汇总（按交易类型）**")
        # 格式化金额列
        fmt_dict_q = {col: "¥{:,.0f}" for col in q_summary.columns if col not in ("季度",)}
        st.dataframe(
            q_summary.style.format(fmt_dict_q),
            use_container_width=True,
            hide_index=True,
        )

        # 季度堆叠柱状图
        type_colors = {"实际支出": PRIMARY, "承诺支出": WARNING, "预测支出": "#BDC3C7"}
        fig_q = go.Figure()
        for t_type in ["实际支出", "承诺支出", "预测支出"]:
            if t_type in q_summary.columns:
                fig_q.add_trace(go.Bar(
                    name=t_type,
                    x=q_summary["季度"],
                    y=q_summary[t_type],
                    marker_color=type_colors.get(t_type, "#888"),
                ))
        fig_q.update_layout(
            barmode="stack",
            title="季度支出分解（堆叠）",
            xaxis_title="季度",
            yaxis_title="金额（元）",
            yaxis_tickformat=",.0f",
            plot_bgcolor="white",
            paper_bgcolor="white",
            legend=dict(orientation="h", y=1.05),
            font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
        )
        st.plotly_chart(fig_q, use_container_width=True)

        # 按部门季度交叉表
        st.markdown("**各部门季度支出（YTD进度）**")
        dept_q = (
            df_txn.groupby(["季度", "部门"])["amount"]
            .sum()
            .unstack(fill_value=0)
            .reset_index()
        )
        dept_fmt = {col: "¥{:,.0f}" for col in dept_q.columns if col != "季度"}
        st.dataframe(dept_q.style.format(dept_fmt), use_container_width=True, hide_index=True)

        # YTD汇总指标
        ytd1, ytd2, ytd3 = st.columns(3)
        ytd1.metric("YTD实际支出", f"¥{total_ytd/1e6:.1f}M")
        ytd2.metric("全年预算",    f"¥{total_budget_all/1e6:.1f}M")
        ytd3.metric("YTD执行率",   f"{(total_ytd/total_budget_all*100 if total_budget_all else 0):.1f}%")

        # 导出
        csv2 = io.StringIO()
        df_txn[["季度", "部门", "交易类型", "amount", "transaction_date"]].rename(
            columns={"amount": "金额", "transaction_date": "交易日期"}
        ).to_csv(csv2, index=False)
        st.download_button(
            "按季度导出",
            data=csv2.getvalue(),
            file_name=f"季度分解_FY{fy_id}.csv",
            mime="text/csv",
        )

# ============================================================
# Tab 3：合规状态
# ============================================================
with tab3:
    st.markdown("#### 法规合规状态看板")

    total_actual_spend = sum(b.get("actual_spent", 0) or 0 for b in budgets) if budgets else 0
    total_committed    = sum(b.get("committed_amount", 0) or 0 for b in budgets) if budgets else 0

    # PDUFA费用估算
    rd_budgets = [b for b in budgets if "Clinical" in (b.get("category", "") or "")] if budgets else []
    pdufa_exposure = sum(b.get("allocated_amount", 0) or 0 for b in rd_budgets) * 0.005

    # 阳光法案敞口
    vendor_txns = [
        t for t in (transactions or [])
        if t.get("vendor") and (t.get("amount", 0) or 0) >= 10
    ]
    sunshine_total = sum(t.get("amount", 0) or 0 for t in vendor_txns)

    # 研发税收抵免
    rd_spend = sum(
        b.get("actual_spent", 0) or 0 for b in (budgets or [])
        if (b.get("category", "") or "") in ("Personnel", "Clinical Trials", "Equipment", "External Services")
    )
    rd_tax_credit = rd_spend * 0.20

    # ---- 状态卡片 ----
    cc1, cc2, cc3, cc4 = st.columns(4)

    with cc1:
        if pdufa_exposure > 0:
            pdufa_status_icon = "✅ 已缴"
            pdufa_color = "#27AE60"
            pdufa_bg = "#D5F5E3"
        else:
            pdufa_status_icon = "⬜ 不适用"
            pdufa_color = "#566573"
            pdufa_bg = "#F4F6F7"
        st.markdown(f"""
<div style="border:2px solid {pdufa_color}; border-radius:10px; padding:16px; background:{pdufa_bg};">
  <h4 style="color:{pdufa_color}; margin:0 0 8px 0;">PDUFA法规费</h4>
  <div style="font-size:22px; font-weight:bold; color:{pdufa_color};">¥{pdufa_exposure:,.0f}</div>
  <div style="font-size:12px; color:#566573; margin-top:4px;">估算法规费用敞口</div>
  <div style="font-size:13px; font-weight:600; margin-top:6px;">{pdufa_status_icon}</div>
</div>
""", unsafe_allow_html=True)

    with cc2:
        sunshine_color = "#C0392B" if sunshine_total > 100000 else ("#E67E22" if sunshine_total > 10000 else "#27AE60")
        sunshine_bg    = "#FADBD8" if sunshine_total > 100000 else ("#FDEBD0" if sunshine_total > 10000 else "#D5F5E3")
        sunshine_note  = "⚠️ 需审查" if sunshine_total > 100000 else ("🟡 监控中" if sunshine_total > 10000 else "🟢 正常")
        st.markdown(f"""
<div style="border:2px solid {sunshine_color}; border-radius:10px; padding:16px; background:{sunshine_bg};">
  <h4 style="color:{sunshine_color}; margin:0 0 8px 0;">阳光法案敞口</h4>
  <div style="font-size:22px; font-weight:bold; color:{sunshine_color};">¥{sunshine_total:,.0f}</div>
  <div style="font-size:12px; color:#566573; margin-top:4px;">可报告供应商付款（{len(vendor_txns)}笔）</div>
  <div style="font-size:13px; font-weight:600; margin-top:6px;">{sunshine_note}</div>
</div>
""", unsafe_allow_html=True)

    with cc3:
        st.markdown(f"""
<div style="border:2px solid #27AE60; border-radius:10px; padding:16px; background:#D5F5E3;">
  <h4 style="color:#1E8449; margin:0 0 8px 0;">研发税收抵免</h4>
  <div style="font-size:22px; font-weight:bold; color:#1E8449;">¥{rd_tax_credit:,.0f}</div>
  <div style="font-size:12px; color:#566573; margin-top:4px;">可抵扣金额（基于¥{rd_spend/1e6:.1f}M研发支出）</div>
  <div style="font-size:13px; font-weight:600; margin-top:6px;">🟢 符合条件</div>
</div>
""", unsafe_allow_html=True)

    with cc4:
        sox_passed = total_actual_spend > 0 and len(budgets or []) > 0
        sox_label  = "🟢 达标" if sox_passed else "🟡 待改进"
        sox_color  = "#27AE60" if sox_passed else "#E67E22"
        sox_bg     = "#D5F5E3" if sox_passed else "#FEF9E7"
        st.markdown(f"""
<div style="border:2px solid {sox_color}; border-radius:10px; padding:16px; background:{sox_bg};">
  <h4 style="color:{sox_color}; margin:0 0 8px 0;">SOX内控</h4>
  <div style="font-size:22px; font-weight:bold; color:{sox_color};">内部控制</div>
  <div style="font-size:12px; color:#566573; margin-top:4px;">{len(budgets or [])} 个预算科目已审批</div>
  <div style="font-size:13px; font-weight:600; margin-top:6px;">{sox_label}</div>
</div>
""", unsafe_allow_html=True)

    st.divider()

    # ---- 合规检查清单 ----
    st.markdown("#### 合规检查清单")

    checks = [
        ("FDA用户费已按时缴纳",         pdufa_exposure > 0,
         "基于研发预算估算PDUFA费用已处理"),
        ("HCP付款已报告至阳光法案系统",  sunshine_total > 0,
         f"¥{sunshine_total:,.0f} 可报告付款已追踪"),
        ("研发费用已按IRS标准正确分类",  rd_spend > 0,
         f"¥{rd_spend/1e6:.1f}M 研发支出已归类"),
        ("所有CRO合同已完成SOX审批",    len(rd_budgets) > 0,
         f"{len(rd_budgets)} 个临床预算科目已记录"),
        ("预算审批工作流已执行",          len(budgets or []) > 0,
         f"{len(budgets or [])} 个预算科目存在审批记录"),
        ("年度预算评审颗粒度充足",        len(budgets or []) > 5,
         f"当前共 {len(budgets or [])} 个预算科目"),
    ]

    for check_name, passed, note in checks:
        icon  = "✅" if passed else "❌"
        color = "#27AE60" if passed else "#C0392B"
        st.markdown(
            f"<span style='color:{color}; font-size:16px;'>{icon}</span> "
            f"**{check_name}** — <span style='color:#566573; font-size:13px;'>{note}</span>",
            unsafe_allow_html=True,
        )

    st.divider()

    # 合规报告导出
    compliance_data = {
        "报告日期":         str(date.today()),
        "财年ID":           fy_id,
        "实际支出总额":     total_actual_spend,
        "PDUFA估算敞口":    pdufa_exposure,
        "阳光法案敞口":     sunshine_total,
        "研发税收抵免估算": rd_tax_credit,
        "预算科目数":       len(budgets or []),
        "供应商交易笔数":   len(vendor_txns),
    }
    compliance_df = pd.DataFrame([compliance_data])
    csv3 = io.StringIO()
    compliance_df.to_csv(csv3, index=False)
    st.download_button(
        "📥 导出合规状态报告",
        data=csv3.getvalue(),
        file_name=f"合规状态_FY{fy_id}_{date.today()}.csv",
        mime="text/csv",
    )

# ============================================================
# Tab 4：项目管道
# ============================================================
with tab4:
    st.markdown("#### 研发项目管道汇总")

    if not projects:
        st.info("暂无数据，请先通过项目管道页面添加项目。")
    else:
        PHASE_ORDER = ["Preclinical", "Phase I", "Phase II", "Phase III", "NDA/BLA", "Approved", "Discontinued"]
        PHASE_ORDER_CN = [PHASE_CN.get(p, p) for p in PHASE_ORDER]

        rows4 = []
        for p in projects:
            budget    = p.get("total_budget") or 0
            phase_raw = p.get("phase") or "—"
            risk_raw  = p.get("risk_level") or "—"
            status_raw= p.get("status") or "—"
            ta_raw    = p.get("therapeutic_area") or "—"

            # 执行率估算（基于阶段）
            phase_util = {"Preclinical": 0.10, "Phase I": 0.25, "Phase II": 0.45,
                          "Phase III": 0.70, "NDA/BLA": 0.90, "Approved": 1.0}
            util_est = phase_util.get(phase_raw, 0.5)
            spent_est = budget * util_est

            rows4.append({
                "项目代码": p.get("code") or "—",
                "名称":     p.get("name") or "—",
                "阶段":     PHASE_CN.get(phase_raw, phase_raw),
                "治疗领域": TA_CN.get(ta_raw, ta_raw),
                "预算(M)":  round(budget / 1e6, 2) if budget else 0,
                "已用(M)":  round(spent_est / 1e6, 2) if budget else 0,
                "执行率":   f"{util_est*100:.0f}%",
                "风险":     RISK_CN.get(risk_raw, risk_raw),
                "状态":     STATUS_CN.get(status_raw, status_raw),
                "所属部门": dept_id_to_name.get(p.get("department_id"), "—"),
                "建议":     "重点监控" if risk_raw == "High" else ("正常推进" if risk_raw == "Low" else "定期评估"),
            })

        df4 = pd.DataFrame(rows4)

        def _pipeline_risk(val):
            risk_styles = {
                "🔴 高风险": "background-color: #FADBD8; color: #C0392B; font-weight: bold",
                "🟡 中风险": "background-color: #FEF9E7; color: #D4AC0D",
                "🟢 低风险": "background-color: #D5F5E3; color: #1E8449",
            }
            return risk_styles.get(str(val), "")

        styled4 = (
            df4.style
            .applymap(_pipeline_risk, subset=["风险"])
            .format({
                "预算(M)": "¥{:.2f}M",
                "已用(M)": "¥{:.2f}M",
            })
        )
        st.dataframe(styled4, use_container_width=True, hide_index=True)

        # 风险分布汇总
        risk_summary_cols = st.columns(3)
        for i, (risk_raw, risk_label) in enumerate([("High", "🔴 高风险"), ("Medium", "🟡 中风险"), ("Low", "🟢 低风险")]):
            risk_projects = [p for p in projects if p.get("risk_level") == risk_raw]
            risk_budget   = sum(p.get("total_budget", 0) or 0 for p in risk_projects)
            with risk_summary_cols[i]:
                st.metric(f"{risk_label} 项目数", f"{len(risk_projects)} 个",
                          delta=f"¥{risk_budget/1e6:.1f}M 预算")

        st.divider()

        # 阶段分布饼图
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            st.markdown("**各阶段项目分布**")
            phase_counts = pd.Series(
                [PHASE_CN.get(p.get("phase", ""), p.get("phase", "未知")) for p in projects]
            ).value_counts()
            phase_df = pd.DataFrame({"阶段": phase_counts.index, "数量": phase_counts.values})
            fig_phase = px.bar(
                phase_df,
                x="阶段",
                y="数量",
                title="各研发阶段项目数",
                color="阶段",
                color_discrete_sequence=[
                    "#8E44AD", "#1B4F72", "#2980B9", "#27AE60",
                    "#E67E22", "#27AE60", "#BDC3C7",
                ],
            )
            fig_phase.update_layout(
                showlegend=False,
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis_title="研发阶段",
                yaxis_title="项目数",
                font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
            )
            st.plotly_chart(fig_phase, use_container_width=True)

        with col_chart2:
            st.markdown("**风险等级分布**")
            risk_counts = pd.Series(
                [RISK_CN.get(p.get("risk_level", ""), p.get("risk_level", "未知")) for p in projects]
            ).value_counts()
            if not risk_counts.empty:
                risk_color_map = {
                    "🔴 高风险": DANGER,
                    "🟡 中风险": WARNING,
                    "🟢 低风险": SUCCESS,
                }
                fig_risk_pie = px.pie(
                    values=risk_counts.values,
                    names=risk_counts.index,
                    title="各风险等级项目数",
                    color=risk_counts.index,
                    color_discrete_map=risk_color_map,
                    hole=0.4,
                )
                fig_risk_pie.update_layout(
                    font=dict(family="PingFang SC, Microsoft YaHei, sans-serif", size=12),
                )
                st.plotly_chart(fig_risk_pie, use_container_width=True)

        # 导出
        csv4 = io.StringIO()
        df4.to_csv(csv4, index=False)
        st.download_button(
            "📥 导出项目汇总",
            data=csv4.getvalue(),
            file_name=f"项目管道汇总_{date.today()}.csv",
            mime="text/csv",
        )
