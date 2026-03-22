"""
医药预算智能管理系统 — 主入口
多页面 Streamlit 应用，侧边栏导航。
"""
import streamlit as st

# 必须是第一条 Streamlit 命令
st.set_page_config(
    page_title="医药预算智能管理系统",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

import sys
import os

# 确保项目根路径在 sys.path 中，使各页面的 utils 导入正常工作
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.api_client import (
    get_budget_summary,
    get_departments,
    get_projects,
    get_alerts,
    health_check,
    seed_db,
)

# ---------------------------------------------------------------------------
# 全局 CSS — 医药专业配色方案
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* 侧边栏背景 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B4F72 0%, #154360 100%);
    }
    [data-testid="stSidebar"] * {
        color: #FDFEFE !important;
    }
    [data-testid="stSidebar"] .stMarkdown p {
        color: #AED6F1 !important;
    }

    /* KPI 指标卡片 */
    [data-testid="metric-container"] {
        background: #F4F6F7;
        border: 1px solid #D5D8DC;
        border-radius: 8px;
        padding: 12px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }

    /* 标题颜色 */
    h1, h2, h3 { color: #1B4F72; }

    /* 严重程度颜色类 */
    .severity-critical { color: #C0392B; font-weight: bold; }
    .severity-high     { color: #E67E22; font-weight: bold; }
    .severity-medium   { color: #F39C12; }
    .severity-low      { color: #27AE60; }

    /* 功能卡片 */
    .feature-card {
        background: #FDFEFE;
        border: 1px solid #D5D8DC;
        border-left: 4px solid #1B4F72;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 8px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .feature-card h4 {
        color: #1B4F72;
        margin: 0 0 6px 0;
        font-size: 15px;
    }
    .feature-card p {
        color: #566573;
        margin: 0;
        font-size: 13px;
        line-height: 1.5;
    }

    /* 错误横幅 */
    .error-banner {
        background: #FADBD8;
        border-left: 4px solid #C0392B;
        padding: 12px 16px;
        border-radius: 4px;
        color: #922B21;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 会话状态初始化
# ---------------------------------------------------------------------------
if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1
if "selected_dept" not in st.session_state:
    st.session_state.selected_dept = None
if "backend_ok" not in st.session_state:
    st.session_state.backend_ok = False

# ---------------------------------------------------------------------------
# 侧边栏
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 💊 医药预算智能管理系统")
    st.markdown("**AI赋能 · 精准管控**")
    st.divider()

    st.markdown("### 财政年度")
    fy = st.selectbox(
        "选择财政年度",
        options=[2024, 2025, 2026],
        index=1,
        key="fy_selector",
        label_visibility="collapsed",
    )
    fy_id_map = {2024: 1, 2025: 2, 2026: 3}
    st.session_state.fiscal_year_id = fy_id_map.get(fy, 1)

    st.divider()
    st.caption("⚡ 由 CrewAI + 千问AI 驱动")
    st.caption("后端服务: `http://127.0.0.1:8000`")

# ---------------------------------------------------------------------------
# 主页内容
# ---------------------------------------------------------------------------
st.title("医药集团预算智能管理平台")
st.subheader("整合AI智能体，实现预算编制、执行监控、合规审查一体化管理")

st.divider()

# ---------------------------------------------------------------------------
# 三大功能卡片
# ---------------------------------------------------------------------------
card1, card2, card3 = st.columns(3)

with card1:
    st.markdown("""
    <div class="feature-card">
        <h4>💡 AI智能分析</h4>
        <p>5个专业AI智能体，自动识别超支风险、合规问题和优化机会</p>
    </div>
    """, unsafe_allow_html=True)

with card2:
    st.markdown("""
    <div class="feature-card">
        <h4>📊 实时监控</h4>
        <p>$263M预算组合，6个部门，5个在研项目，实时掌握执行动态</p>
    </div>
    """, unsafe_allow_html=True)

with card3:
    st.markdown("""
    <div class="feature-card">
        <h4>⚖️ 合规保障</h4>
        <p>FDA法规费用追踪、阳光法案监控、SOX内控合规自动检查</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ---------------------------------------------------------------------------
# 后端连接检查
# ---------------------------------------------------------------------------
with st.spinner("正在检查后端服务连接..."):
    backend_ok = health_check()
    st.session_state.backend_ok = backend_ok

if not backend_ok:
    st.markdown("""
    <div class="error-banner">
        ⚠️ 后端服务未启动，请运行: <code>./run.sh</code><br>
        或执行: <code>uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000</code>
    </div>
    """, unsafe_allow_html=True)
else:
    st.success("✅ 后端服务连接正常", icon=None)

# ---------------------------------------------------------------------------
# 演示数据加载按钮
# ---------------------------------------------------------------------------
col_seed, col_spacer = st.columns([1, 4])
with col_seed:
    if st.button("🌱 加载演示数据", use_container_width=True, disabled=not backend_ok):
        with st.spinner("正在导入演示数据..."):
            result = seed_db()
        if result:
            st.success("演示数据加载成功！请前往【执行仪表盘】查看数据。")
        else:
            st.error("数据导入失败，请检查后端日志。")

# ---------------------------------------------------------------------------
# 实时 KPI 指标（仅后端可达时显示）
# ---------------------------------------------------------------------------
if backend_ok:
    st.divider()
    st.markdown("### 关键经营指标")

    with st.spinner("正在加载汇总数据..."):
        summary = get_budget_summary(year_id=st.session_state.fiscal_year_id)
        projects = get_projects()
        alerts = get_alerts()

    if summary:
        total_alloc   = summary.get("total_allocated", 0)
        total_actual  = summary.get("total_actual", 0)
        total_commit  = summary.get("total_committed", 0)
        util_pct      = summary.get("utilization_pct", 0)

        k1, k2, k3, k4 = st.columns(4)

        with k1:
            st.metric(
                label="📦 总预算规模",
                value=f"¥{total_alloc/1e6:.1f}M",
                help="当前财政年度所有部门预算合计",
            )
        with k2:
            st.metric(
                label="💸 YTD实际支出",
                value=f"¥{total_actual/1e6:.1f}M",
                delta=f"{util_pct:.1f}% 利用率",
                help="本年度截至今日的实际支出总额",
            )
        with k3:
            util_delta = util_pct - 60.0
            st.metric(
                label="📈 预算利用率",
                value=f"{util_pct:.1f}%",
                delta=f"{util_delta:+.1f}pp vs 目标60%",
                delta_color="normal",
                help="实际支出占预算总额的百分比",
            )
        with k4:
            active_projects = [p for p in projects if p.get("status") == "Active"] if projects else []
            st.metric(
                label="🔬 在研项目",
                value=f"{len(active_projects)} 个",
                help="当前处于活跃状态的研发项目数量",
            )
    else:
        st.info("暂无预算数据。请点击【加载演示数据】以填充示例记录。")
