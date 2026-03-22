"""
第2页：预算管理
按部门、类别筛选，查看、新增预算行，导出 CSV。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import io

import pandas as pd
import streamlit as st

from utils.api_client import (
    create_budget,
    get_budgets,
    get_departments,
    get_variance_report,
    health_check,
)
from utils.charts import variance_heatmap

try:
    st.set_page_config(
        page_title="预算管理 · 医药预算管理",
        page_icon="📦",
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
[data-testid="metric-container"] {
    background: #F4F6F7;
    border: 1px solid #D5D8DC;
    border-radius: 8px;
    padding: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07);
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 页面标题
# ---------------------------------------------------------------------------
st.title("📦 预算管理")
st.caption("查看、筛选和管理各部门、各费用类别的预算行")

if not health_check():
    st.error("⚠️ 后端服务未启动，请先启动服务器。")
    st.stop()

# ---------------------------------------------------------------------------
# 加载基础数据
# ---------------------------------------------------------------------------
@st.cache_data(ttl=30)
def load_departments():
    return get_departments()


@st.cache_data(ttl=30)
def load_budgets(dept_id, year_id, category):
    filters = {}
    if dept_id:
        filters["dept_id"] = dept_id
    if year_id:
        filters["year_id"] = year_id
    if category:
        filters["category"] = category
    return get_budgets(filters if filters else None)


# 中文费用类别列表（与后端 category 字段对应）
BUDGET_CATEGORIES_ZH = [
    "人员薪酬",
    "CRO合同",
    "设备采购",
    "原料药",
    "场地费用",
    "受试者费用",
    "数据管理",
    "FDA法规费",
    "咨询顾问",
    "生产制造",
    "质量控制",
    "IT系统",
    "其他",
]

departments      = load_departments()
dept_options     = {d["name"]: d["id"] for d in departments} if departments else {}
dept_id_to_name  = {d["id"]: d["name"] for d in departments} if departments else {}

# ---------------------------------------------------------------------------
# 筛选行（3 列）
# ---------------------------------------------------------------------------
st.markdown("### 筛选条件")
fcol1, fcol2, fcol3 = st.columns(3)

with fcol1:
    dept_names          = ["全部部门"] + list(dept_options.keys())
    selected_dept_name  = st.selectbox("部门筛选", dept_names, label_visibility="visible")
    selected_dept_id    = (
        dept_options.get(selected_dept_name)
        if selected_dept_name != "全部部门"
        else None
    )

with fcol2:
    cat_options      = ["全部类别"] + BUDGET_CATEGORIES_ZH
    selected_category = st.selectbox("费用类别", cat_options)
    filter_category   = selected_category if selected_category != "全部类别" else None

with fcol3:
    fy_display = {1: "FY2024", 2: "FY2025", 3: "FY2026"}
    fy_opts    = list(fy_display.keys())
    selected_fy = st.selectbox(
        "显示",
        fy_opts,
        format_func=lambda x: fy_display[x],
        index=fy_opts.index(st.session_state.fiscal_year_id)
        if st.session_state.fiscal_year_id in fy_opts
        else 0,
    )

# ---------------------------------------------------------------------------
# 预算主表
# ---------------------------------------------------------------------------
with st.spinner("正在加载预算数据..."):
    budgets = load_budgets(selected_dept_id, selected_fy, filter_category)

st.divider()

if not budgets:
    st.info("所选筛选条件下暂无预算行，请调整筛选条件或加载演示数据。")
else:
    rows = []
    for b in budgets:
        alloc       = b.get("allocated_amount", 0)  or 0
        actual      = b.get("actual_spent", 0)       or 0
        committed   = b.get("committed_amount", 0)   or 0
        remaining   = alloc - actual
        exec_rate   = (actual / alloc * 100) if alloc else 0
        dept_name   = dept_id_to_name.get(b.get("department_id"), f"部门{b.get('department_id')}")

        # 执行状态
        if exec_rate > 110:
            status = "🔴超支"
        elif exec_rate >= 90:
            status = "🟢正常"
        elif exec_rate >= 70:
            status = "🟡偏低"
        else:
            status = "⚪闲置"

        rows.append({
            "ID":         b.get("id"),
            "部门":       dept_name,
            "费用类别":   b.get("category", "—"),
            "预算金额(M)": round(alloc  / 1e6, 3),
            "已承诺(M)":  round(committed / 1e6, 3),
            "实际支出(M)": round(actual / 1e6, 3),
            "剩余(M)":    round(remaining / 1e6, 3),
            "执行率%":    round(exec_rate, 1),
            "状态":       status,
            "备注":       b.get("notes", "") or "",
        })

    df = pd.DataFrame(rows)

    # 执行状态颜色函数
    def _style_status(val):
        if "🔴" in str(val):
            return "background-color: #FADBD8; color: #C0392B; font-weight: bold"
        elif "🟢" in str(val):
            return "background-color: #D5F5E3; color: #1E8449"
        elif "🟡" in str(val):
            return "background-color: #FEF9E7; color: #D4AC0D"
        elif "⚪" in str(val):
            return "background-color: #F2F3F4; color: #566573"
        return ""

    def _style_exec_rate(val):
        if isinstance(val, (int, float)):
            if val > 110:
                return "background-color: #FADBD8; color: #C0392B; font-weight: bold"
            elif val >= 90:
                return "background-color: #D5F5E3; color: #1E8449"
            elif val >= 70:
                return "background-color: #FEF9E7; color: #D4AC0D"
            else:
                return "background-color: #F2F3F4; color: #566573"
        return ""

    display_cols = ["部门", "费用类别", "预算金额(M)", "已承诺(M)", "实际支出(M)", "剩余(M)", "执行率%", "状态"]

    styled = (
        df[display_cols + ["备注"]]
        .style
        .applymap(_style_status,    subset=["状态"])
        .applymap(_style_exec_rate, subset=["执行率%"])
        .format({
            "预算金额(M)":  "{:.2f}",
            "已承诺(M)":   "{:.2f}",
            "实际支出(M)": "{:.2f}",
            "剩余(M)":     "{:.2f}",
            "执行率%":     "{:.1f}%",
        })
    )

    st.markdown(f"**共找到 {len(rows)} 条预算行**")
    st.dataframe(
        styled,
        use_container_width=True,
        hide_index=True,
        column_config={
            "执行率%": st.column_config.ProgressColumn(
                label="执行率%",
                format="%.1f%%",
                min_value=0,
                max_value=150,
            ),
        },
    )

    total_alloc  = sum(r["预算金额(M)"] for r in rows)
    total_actual = sum(r["实际支出(M)"] for r in rows)
    total_remain = sum(r["剩余(M)"]    for r in rows)
    util_overall = (total_actual / total_alloc * 100) if total_alloc else 0

    st.caption(
        f"合计 — 预算：**¥{total_alloc:.2f}M** | "
        f"实际支出：**¥{total_actual:.2f}M** | "
        f"剩余：**¥{total_remain:.2f}M** | "
        f"整体执行率：**{util_overall:.1f}%**"
    )

    # 导出 CSV
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False, encoding="utf-8-sig")
    st.download_button(
        label="📥 导出CSV",
        data=csv_buf.getvalue().encode("utf-8-sig"),
        file_name=f"预算明细_{fy_display[selected_fy]}_{selected_dept_name}.csv",
        mime="text/csv",
    )

# ---------------------------------------------------------------------------
# 方差热力图
# ---------------------------------------------------------------------------
st.divider()
st.markdown("### 方差热力图")
st.caption("（正值=节余，负值=超支）")

with st.spinner("正在加载方差数据..."):
    heatmap_data = load_budgets(selected_dept_id, selected_fy, None)

if heatmap_data:
    # 补充 department_name 字段
    for b in heatmap_data:
        if not b.get("department_name"):
            b["department_name"] = dept_id_to_name.get(
                b.get("department_id"), f"部门{b.get('department_id')}"
            )
    fig_heatmap = variance_heatmap(heatmap_data)
    fig_heatmap.update_layout(
        title="各部门 × 费用类别 方差热力图（%）",
        xaxis_title="费用类别",
        yaxis_title="部门",
        colorbar=dict(title="方差%"),
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)
else:
    st.info("暂无数据可生成热力图。")

# ---------------------------------------------------------------------------
# 新增预算行表单
# ---------------------------------------------------------------------------
st.divider()
with st.expander("➕ 新增预算行"):
    if not departments:
        st.warning("未找到部门数据，请先通过 API 添加部门。")
    else:
        with st.form("add_budget_form"):
            st.markdown("#### 填写新预算行信息")
            form_col1, form_col2 = st.columns(2)

            with form_col1:
                form_dept = st.selectbox(
                    "所属部门 *",
                    options=list(dept_options.keys()),
                )
                form_category = st.selectbox(
                    "费用类别 *",
                    BUDGET_CATEGORIES_ZH,
                )
                fy_display_inv = {v: k for k, v in fy_display.items()}
                form_fy = st.selectbox(
                    "财政年度 *",
                    [1, 2, 3],
                    format_func=lambda x: fy_display[x],
                )

            with form_col2:
                form_allocated = st.number_input(
                    "预算金额（万元）*",
                    min_value=0.0,
                    step=10.0,
                    format="%.2f",
                    help="请以万元（CNY）为单位填写，系统将自动换算",
                )
                form_committed = st.number_input(
                    "已承诺金额（万元）",
                    min_value=0.0,
                    step=1.0,
                    format="%.2f",
                )
                form_notes = st.text_area("备注", height=80, placeholder="可填写预算说明或审批依据...")

            submitted = st.form_submit_button("✅ 提交", type="primary")

            if submitted:
                if form_allocated <= 0:
                    st.error("预算金额必须大于 0。")
                else:
                    # 万元 → 元
                    payload = {
                        "department_id":   dept_options[form_dept],
                        "fiscal_year_id":  form_fy,
                        "category":        form_category,
                        "allocated_amount": form_allocated * 10_000,
                        "committed_amount": form_committed * 10_000,
                        "actual_spent":    0.0,
                        "notes":           form_notes or None,
                    }
                    with st.spinner("正在提交预算行..."):
                        result = create_budget(payload)
                    if result.get("id"):
                        st.success(f"预算行创建成功（ID：{result['id']}）")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error("预算行创建失败，请检查是否存在相同部门/类别/年度的重复记录。")
