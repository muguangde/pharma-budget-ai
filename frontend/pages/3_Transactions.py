"""
第3页：交易台账
筛选、查看、录入和删除交易记录。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from utils.api_client import (
    create_transaction,
    delete_transaction,
    get_budgets,
    get_departments,
    get_projects,
    get_transactions,
    health_check,
)
from utils.charts import monthly_spend_line

try:
    st.set_page_config(
        page_title="交易台账 · 医药预算管理",
        page_icon="📋",
        layout="wide",
    )
except Exception:
    pass

if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
h1, h2, h3 { color: #1B4F72; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 页面标题
# ---------------------------------------------------------------------------
st.title("📋 交易台账")
st.caption("全部实际支出、承诺付款和预测记录的详细台账")

if not health_check():
    st.error("⚠️ 后端服务未启动，请先启动服务器。")
    st.stop()

# ---------------------------------------------------------------------------
# 加载基础数据
# ---------------------------------------------------------------------------
@st.cache_data(ttl=30)
def load_reference():
    depts    = get_departments()
    budgets  = get_budgets()
    projects = get_projects()
    return depts, budgets, projects


@st.cache_data(ttl=30)
def load_transactions(start_dt, end_dt, txn_type_en):
    filters = {}
    if start_dt:
        filters["start_date"] = str(start_dt)
    if end_dt:
        filters["end_date"] = str(end_dt)
    if txn_type_en and txn_type_en != "All":
        filters["type"] = txn_type_en
    return get_transactions(filters if filters else None)


with st.spinner("正在加载基础数据..."):
    departments, budgets, projects = load_reference()

dept_id_to_name  = {d["id"]: d["name"] for d in departments} if departments else {}
budget_id_to_info = {
    b["id"]: {
        "dept":     dept_id_to_name.get(b.get("department_id"), ""),
        "category": b.get("category", ""),
    }
    for b in budgets
} if budgets else {}
project_id_to_name = {p["id"]: p["name"] for p in projects} if projects else {}

# 交易类型中英映射
TXN_TYPE_ZH_TO_EN = {
    "全部":     "All",
    "实际支出": "Actual",
    "承诺付款": "Commitment",
    "预测支出": "Forecast",
}
TXN_TYPE_EN_TO_ZH = {v: k for k, v in TXN_TYPE_ZH_TO_EN.items() if v != "All"}

TXN_TYPE_ICON = {
    "Actual":     "实际支出🔵",
    "Commitment": "承诺付款🟠",
    "Forecast":   "预测支出⚪",
}

TXN_TYPE_STYLE = {
    "Actual":     "background-color: #D6EAF8; color: #1A5276",
    "Commitment": "background-color: #FDEBD0; color: #784212",
    "Forecast":   "background-color: #F2F3F4; color: #566573",
}

# ---------------------------------------------------------------------------
# 筛选行（3 列）
# ---------------------------------------------------------------------------
st.markdown("### 筛选条件")
f1, f2, f3 = st.columns(3)

with f1:
    st.markdown("**日期范围**")
    date_start = st.date_input("开始日期", value=date.today() - timedelta(days=365), label_visibility="collapsed")
    date_end   = st.date_input("结束日期", value=date.today(),                         label_visibility="collapsed")

with f2:
    txn_type_zh = st.selectbox(
        "交易类型",
        list(TXN_TYPE_ZH_TO_EN.keys()),
    )
    txn_type_en = TXN_TYPE_ZH_TO_EN[txn_type_zh]

with f3:
    search_desc = st.text_input("关键词搜索", placeholder="按描述或供应商筛选...")

# ---------------------------------------------------------------------------
# 月度支出趋势图
# ---------------------------------------------------------------------------
with st.spinner("正在加载交易数据..."):
    transactions = load_transactions(date_start, date_end, txn_type_en)

st.divider()
st.markdown("### 月度支出趋势")

if transactions:
    fig_line = monthly_spend_line(transactions)
    fig_line.update_layout(
        title="月度累计支出趋势",
        xaxis_title="月份",
        yaxis_title="累计金额（元）",
    )
    # 图例中文化
    for trace in fig_line.data:
        trace.name = TXN_TYPE_EN_TO_ZH.get(trace.name, trace.name)
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("所选筛选条件下暂无交易记录。")

# ---------------------------------------------------------------------------
# 交易台账明细表
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 交易明细")

if transactions:
    # 本地关键词搜索
    filtered_txns = transactions
    if search_desc:
        kw = search_desc.lower()
        filtered_txns = [
            t for t in transactions
            if kw in (t.get("description", "") or "").lower()
            or kw in (t.get("vendor", "") or "").lower()
        ]

    if not filtered_txns:
        st.info("未找到匹配关键词的交易记录。")
    else:
        rows = []
        for t in filtered_txns:
            budget_info = budget_id_to_info.get(t.get("budget_id"), {})
            proj_name   = project_id_to_name.get(t.get("project_id"), "—") if t.get("project_id") else "—"
            amount_wan  = (t.get("amount", 0) or 0) / 10_000  # 元 → 万元

            rows.append({
                "ID":       t.get("id"),
                "日期":     t.get("transaction_date", ""),
                "描述":     t.get("description", ""),
                "供应商":   t.get("vendor", "") or "—",
                "金额(万元)": round(amount_wan, 2),
                "类型":     TXN_TYPE_ICON.get(t.get("transaction_type", ""), t.get("transaction_type", "—")),
                "_type_raw": t.get("transaction_type", ""),
                "预算科目": f"{budget_info.get('dept', '—')} / {budget_info.get('category', '—')}",
                "项目":     proj_name,
                "审批人":   t.get("approved_by", "") or "—",
            })

        df_txn = pd.DataFrame(rows)

        def _type_style(val):
            for en_type, label in TXN_TYPE_ICON.items():
                if label == val:
                    return TXN_TYPE_STYLE.get(en_type, "")
            return ""

        display_cols = ["日期", "描述", "供应商", "金额(万元)", "类型", "预算科目", "项目", "审批人"]

        styled_txn = (
            df_txn[display_cols]
            .style
            .applymap(_type_style, subset=["类型"])
            .format({"金额(万元)": "{:.2f}"})
        )

        total_amount_wan = sum(r["金额(万元)"] for r in rows)
        st.markdown(f"**共找到 {len(rows)} 条交易记录**")
        st.dataframe(styled_txn, use_container_width=True, hide_index=True)
        st.caption(
            f"合计金额：**¥{total_amount_wan:,.2f} 万元**（{len(rows)} 笔交易）"
        )

        # 删除操作区
        with st.expander("🗑️ 删除交易记录"):
            st.warning("删除交易记录将撤销其对预算的影响，请谨慎操作。")
            for t in filtered_txns[:50]:
                dc1, dc2, dc3 = st.columns([4, 2, 1])
                amount_wan_row = (t.get("amount", 0) or 0) / 10_000
                t_type_zh = TXN_TYPE_EN_TO_ZH.get(t.get("transaction_type", ""), t.get("transaction_type", ""))
                with dc1:
                    st.text(f"#{t['id']} — {(t.get('description', '') or '')[:50]}")
                with dc2:
                    st.text(f"{t_type_zh} · ¥{amount_wan_row:,.1f}万")
                with dc3:
                    if st.button("删除", key=f"del_txn_{t['id']}"):
                        with st.spinner(f"正在删除交易记录 #{t['id']}..."):
                            result = delete_transaction(t["id"])
                        if result.get("deleted_id"):
                            st.success(f"交易记录 #{t['id']} 已删除。")
                            st.cache_data.clear()
                            st.rerun()
                        else:
                            st.error("删除失败，请重试。")
else:
    st.info("所选日期范围和类型下暂无交易记录。")

# ---------------------------------------------------------------------------
# 录入交易表单
# ---------------------------------------------------------------------------
st.divider()
with st.expander("➕ 录入交易"):
    if not budgets:
        st.warning("未找到预算行，请先在【预算管理】页面创建预算行。")
    else:
        budget_options = {
            f"#{b['id']} — {dept_id_to_name.get(b.get('department_id'), '?')} / {b.get('category', '?')}": b["id"]
            for b in budgets
        }
        project_options = {"（不关联项目）": None}
        if projects:
            project_options.update({p["name"]: p["id"] for p in projects})

        with st.form("add_txn_form"):
            st.markdown("#### 录入新交易")
            tc1, tc2 = st.columns(2)

            with tc1:
                form_budget = st.selectbox(
                    "预算科目 *",
                    list(budget_options.keys()),
                    help="选择此交易归属的预算行",
                )
                form_project = st.selectbox(
                    "关联项目（可选）",
                    list(project_options.keys()),
                )
                form_type_zh = st.selectbox(
                    "交易类型 *",
                    ["实际支出", "承诺付款", "预测支出"],
                )
                form_amount_wan = st.number_input(
                    "金额（万元）*",
                    min_value=0.01,
                    step=1.0,
                    format="%.2f",
                    help="请以万元（CNY）为单位填写",
                )
                form_date = st.date_input("交易日期 *", value=date.today())

            with tc2:
                form_desc     = st.text_input("描述 *", placeholder="请输入交易摘要...")
                form_vendor   = st.text_input("供应商",    placeholder="供应商名称")
                form_invoice  = st.text_input("发票号",    placeholder="发票编号（如适用）")
                form_approved = st.text_input("审批人",    placeholder="审批人姓名")

            sub_txn = st.form_submit_button("✅ 提交", type="primary")

            if sub_txn:
                if not form_desc.strip():
                    st.error("交易描述不能为空。")
                elif form_amount_wan <= 0:
                    st.error("交易金额必须大于 0。")
                else:
                    # 交易类型中文 → 英文
                    type_zh_to_en = {
                        "实际支出": "Actual",
                        "承诺付款": "Commitment",
                        "预测支出": "Forecast",
                    }
                    payload = {
                        "budget_id":        budget_options[form_budget],
                        "project_id":       project_options.get(form_project),
                        "transaction_type": type_zh_to_en.get(form_type_zh, "Actual"),
                        "amount":           form_amount_wan * 10_000,  # 万元 → 元
                        "description":      form_desc.strip(),
                        "vendor":           form_vendor.strip() or None,
                        "invoice_number":   form_invoice.strip() or None,
                        "transaction_date": str(form_date),
                        "approved_by":      form_approved.strip() or None,
                    }
                    with st.spinner("正在提交交易记录..."):
                        result = create_transaction(payload)
                    if result.get("id"):
                        st.success(f"交易记录录入成功（ID：{result['id']}）")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error("交易录入失败，请确认预算行 ID 是否存在。")
