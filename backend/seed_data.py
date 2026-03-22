"""
Seed data for the Pharma Budget AI system.

Run via:
    python -c "from backend.database import SessionLocal, init_db; init_db(); \
               from backend.seed_data import seed_all; \
               db = SessionLocal(); print(seed_all(db)); db.close()"
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Dict

from sqlalchemy.orm import Session

from backend.models import (
    BudgetAlert,
    Budget,
    Department,
    FiscalYear,
    Project,
    Transaction,
)

logger = logging.getLogger(__name__)

M = 1_000_000  # multiply millions → USD


def seed_all(db: Session) -> Dict[str, int]:
    """
    Idempotent seed function.  Skips everything if FiscalYear 2025 already exists.

    Returns a dict of counts: departments, budgets, projects, transactions, alerts.
    """
    # ------------------------------------------------------------------ #
    # Guard: skip if already seeded
    # ------------------------------------------------------------------ #
    existing_fy = db.query(FiscalYear).filter(FiscalYear.year == 2025).first()
    if existing_fy:
        logger.info("FiscalYear 2025 already exists – skipping seed.")
        n_dept = db.query(Department).count()
        n_bud = db.query(Budget).count()
        n_proj = db.query(Project).count()
        n_tx = db.query(Transaction).count()
        n_alert = db.query(BudgetAlert).count()
        return {
            "departments": n_dept,
            "budgets": n_bud,
            "projects": n_proj,
            "transactions": n_tx,
            "alerts": n_alert,
        }

    # ------------------------------------------------------------------ #
    # 1. Fiscal Year
    # ------------------------------------------------------------------ #
    fy2025 = FiscalYear(
        year=2025,
        is_active=True,
        start_date=date(2025, 1, 1),
        end_date=date(2025, 12, 31),
    )
    db.add(fy2025)
    db.flush()  # obtain fy2025.id

    # ------------------------------------------------------------------ #
    # 2. Departments  (6)
    # ------------------------------------------------------------------ #
    dept_data = [
        dict(name="肿瘤研发部",   code="ONC-RD",   category="R&D",           head_name="陈博士（Sarah Chen）"),
        dict(name="心血管研发部", code="CARD-RD",  category="R&D",           head_name="韦博士（Marcus Webb）"),
        dict(name="临床运营部",   code="CLIN-OPS", category="Clinical",      head_name="哈洛女士（Jennifer Harlow）"),
        dict(name="法规事务部",   code="REG-AFF",  category="Regulatory",    head_name="托雷斯先生（Michael Torres）"),
        dict(name="药品生产部",   code="DRUG-MFG", category="Manufacturing", head_name="金女士（Patricia Kim）"),
        dict(name="行政管理部",   code="G-AND-A",  category="G&A",           head_name="奥卡福先生（Robert Okafor）"),
    ]
    depts: Dict[str, Department] = {}
    for d in dept_data:
        obj = Department(**d)
        db.add(obj)
        depts[d["code"]] = obj
    db.flush()

    # ------------------------------------------------------------------ #
    # 3. Budget lines  (16)
    #    Stored in actual USD (amounts × 1_000_000)
    # ------------------------------------------------------------------ #
    budget_data = [
        # 肿瘤研发部
        dict(dept="ONC-RD",   fy=fy2025, category="人员薪酬", allocated=18.5 * M, actual=10.8 * M),
        dict(dept="ONC-RD",   fy=fy2025, category="CRO合同",  allocated=42.0 * M, actual=28.1 * M),
        dict(dept="ONC-RD",   fy=fy2025, category="设备采购", allocated= 6.2 * M, actual= 7.4 * M),
        dict(dept="ONC-RD",   fy=fy2025, category="原料药",   allocated=15.0 * M, actual= 8.2 * M),
        # 心血管研发部
        dict(dept="CARD-RD",  fy=fy2025, category="人员薪酬", allocated=12.0 * M, actual= 6.9 * M),
        dict(dept="CARD-RD",  fy=fy2025, category="CRO合同",  allocated=28.0 * M, actual=14.3 * M),
        # 临床运营部
        dict(dept="CLIN-OPS", fy=fy2025, category="场地费用",   allocated=35.0 * M, actual=22.7 * M),
        dict(dept="CLIN-OPS", fy=fy2025, category="受试者费用", allocated= 8.5 * M, actual= 4.1 * M),
        dict(dept="CLIN-OPS", fy=fy2025, category="数据管理",   allocated= 5.5 * M, actual= 2.8 * M),
        # 法规事务部
        dict(dept="REG-AFF",  fy=fy2025, category="FDA法规费", allocated= 4.2 * M, actual= 4.2 * M),
        dict(dept="REG-AFF",  fy=fy2025, category="人员薪酬",  allocated= 6.8 * M, actual= 3.7 * M),
        dict(dept="REG-AFF",  fy=fy2025, category="咨询顾问",  allocated= 3.5 * M, actual= 4.9 * M),
        # 药品生产部
        dict(dept="DRUG-MFG", fy=fy2025, category="原料药生产", allocated=55.0 * M, actual=28.5 * M),
        dict(dept="DRUG-MFG", fy=fy2025, category="质量控制",   allocated=12.0 * M, actual= 5.8 * M),
        # 行政管理部
        dict(dept="G-AND-A",  fy=fy2025, category="人员薪酬", allocated= 8.0 * M, actual= 4.2 * M),
        dict(dept="G-AND-A",  fy=fy2025, category="IT系统",   allocated= 3.2 * M, actual= 1.1 * M),
    ]

    budgets: Dict[str, Budget] = {}  # keyed by "DEPT_CODE|category"
    for b in budget_data:
        dept_obj = depts[b["dept"]]
        obj = Budget(
            department_id=dept_obj.id,
            fiscal_year_id=b["fy"].id,
            category=b["category"],
            allocated_amount=b["allocated"],
            committed_amount=0.0,
            actual_spent=b["actual"],
            notes=None,
        )
        db.add(obj)
        budgets[f"{b['dept']}|{b['category']}"] = obj
    db.flush()

    # ------------------------------------------------------------------ #
    # 4. Projects  (5)
    # ------------------------------------------------------------------ #
    project_data = [
        dict(
            name="OMC-1001激酶抑制剂",
            code="OMC-1001",
            dept="ONC-RD",
            phase="Phase II",
            therapeutic_area="肿瘤学",
            start_date=date(2023, 6, 1),
            expected_end_date=date(2026, 12, 31),
            total_budget=85.0 * M,
            risk_level="High",
        ),
        dict(
            name="OMC-2001 PCSK9抑制剂",
            code="OMC-2001",
            dept="CARD-RD",
            phase="Phase III",
            therapeutic_area="心血管",
            start_date=date(2022, 9, 1),
            expected_end_date=date(2026, 6, 30),
            total_budget=120.0 * M,
            risk_level="Medium",
        ),
        dict(
            name="OMC-3001 PD-L1抗体",
            code="OMC-3001",
            dept="ONC-RD",
            phase="Phase I",
            therapeutic_area="肿瘤学",
            start_date=date(2024, 3, 1),
            expected_end_date=date(2025, 12, 31),
            total_budget=35.0 * M,
            risk_level="High",
        ),
        dict(
            name="OMC-4001 ACE2调节剂",
            code="OMC-4001",
            dept="CARD-RD",
            phase="Preclinical",
            therapeutic_area="心血管",
            start_date=date(2024, 1, 1),
            expected_end_date=date(2025, 12, 31),
            total_budget=18.0 * M,
            risk_level="Low",
        ),
        dict(
            name="OMC-5001 NDA申报",
            code="OMC-5001",
            dept="REG-AFF",
            phase="NDA/BLA",
            therapeutic_area="肿瘤学",
            start_date=date(2025, 1, 1),
            expected_end_date=date(2026, 3, 31),
            total_budget=22.0 * M,
            risk_level="Medium",
        ),
    ]

    projects: Dict[str, Project] = {}
    for p in project_data:
        dept_obj = depts[p["dept"]]
        obj = Project(
            name=p["name"],
            code=p["code"],
            department_id=dept_obj.id,
            phase=p["phase"],
            therapeutic_area=p["therapeutic_area"],
            start_date=p["start_date"],
            expected_end_date=p["expected_end_date"],
            total_budget=p["total_budget"],
            status="Active",
            risk_level=p["risk_level"],
        )
        db.add(obj)
        projects[p["code"]] = obj
    db.flush()

    # ------------------------------------------------------------------ #
    # 5. Transactions  (15)
    # ------------------------------------------------------------------ #
    #  Helper to resolve budget key
    def bk(dept_code: str, category: str) -> Budget:
        return budgets[f"{dept_code}|{category}"]

    tx_data = [
        # 1. 科文斯CRO第二季度发票 – OMC-2001
        dict(
            budget=bk("CARD-RD", "CRO合同"),
            project=projects["OMC-2001"],
            tx_type="Actual",
            amount=4_200_000.0,
            description="科文斯CRO第二季度发票 – OMC-2001三期监查与数据管理",
            vendor="科文斯（Labcorp Drug Development）",
            invoice_number="CVN-2025-Q2-0847",
            tx_date=date(2025, 4, 15),
            approved_by="韦博士（Marcus Webb）",
        ),
        # 2. OMC-1001 12个临床中心激活费
        dict(
            budget=bk("CLIN-OPS", "场地费用"),
            project=projects["OMC-1001"],
            tx_type="Actual",
            amount=540_000.0,
            description="OMC-1001二期临床中心激活费 – 12家研究中心 × 每家45,000美元",
            vendor="多家CRO机构",
            invoice_number="CLIN-OPS-SA-2025-001",
            tx_date=date(2025, 3, 31),
            approved_by="哈洛女士（Jennifer Harlow）",
        ),
        # 3. FDA PDUFA申报费 – OMC-5001
        dict(
            budget=bk("REG-AFF", "FDA法规费"),
            project=projects["OMC-5001"],
            tx_type="Actual",
            amount=4_197_169.0,
            description="FDA PDUFA VII NDA申报费 – OMC-5001肿瘤学NDA提交",
            vendor="美国食品药品监督管理局",
            invoice_number="FDA-PDUFA-2025-OMC5001",
            tx_date=date(2025, 1, 10),
            approved_by="托雷斯先生（Michael Torres）",
        ),
        # 4. 朗沙制药原料药采购 – OMC-2001
        dict(
            budget=bk("DRUG-MFG", "原料药生产"),
            project=projects["OMC-2001"],
            tx_type="Actual",
            amount=8_500_000.0,
            description="朗沙制药 – OMC-2001 PCSK9抑制剂原料药批次采购（3批GMP生产）",
            vendor="朗沙制药（Lonza AG）",
            invoice_number="LON-2025-API-0312",
            tx_date=date(2025, 5, 20),
            approved_by="金女士（Patricia Kim）",
        ),
        # 5. 方案修订法律及临床费用 – OMC-1001
        dict(
            budget=bk("ONC-RD", "CRO合同"),
            project=projects["OMC-1001"],
            tx_type="Actual",
            amount=285_000.0,
            description="方案修订第3版 – 法律审查、临床运营及IRB重新提交费用",
            vendor="昆泰IMS（IQVIA）",
            invoice_number="IQV-2025-AMD3-0156",
            tx_date=date(2025, 4, 28),
            approved_by="陈博士（Sarah Chen）",
        ),
        # 6. Medidata Rave系统年费 – 临床运营部
        dict(
            budget=bk("CLIN-OPS", "数据管理"),
            project=None,
            tx_type="Actual",
            amount=380_000.0,
            description="Medidata Rave EDC平台年度续费 – 2025财年企业许可证",
            vendor="美迪达解决方案（Dassault Systèmes）",
            invoice_number="MED-2025-RAVE-0001",
            tx_date=date(2025, 1, 31),
            approved_by="哈洛女士（Jennifer Harlow）",
        ),
        # 7. 赛默飞设备超支采购 – 肿瘤研发部（导致设备预算超支）
        dict(
            budget=bk("ONC-RD", "设备采购"),
            project=projects["OMC-1001"],
            tx_type="Actual",
            amount=1_200_000.0,
            description=(
                "赛默飞Orbitrap Exploris 480质谱仪 – OMC-1001生物标志物项目非预算资本采购"
                "（资本支出周期外审批）"
            ),
            vendor="赛默飞世尔科技（Thermo Fisher Scientific）",
            invoice_number="TFS-2025-CAP-0089",
            tx_date=date(2025, 5, 15),
            approved_by="陈博士（Sarah Chen）",
        ),
        # 8. 法规咨询超支（FDA问询响应）– 法规事务部
        dict(
            budget=bk("REG-AFF", "咨询顾问"),
            project=projects["OMC-5001"],
            tx_type="Actual",
            amount=1_400_000.0,
            description=(
                "法规咨询费 – OMC-5001 NDA收到FDA补充信息要求14项，"
                "需外部法律顾问响应，每项约10万美元"
            ),
            vendor="绿叶健康法规咨询公司",
            invoice_number="GH-2025-REG-0214",
            tx_date=date(2025, 6, 30),
            approved_by="托雷斯先生（Michael Torres）",
        ),
        # 9. OMC-3001一期受试者费用Q1
        dict(
            budget=bk("CLIN-OPS", "受试者费用"),
            project=projects["OMC-3001"],
            tx_type="Actual",
            amount=240_000.0,
            description="OMC-3001一期受试者费用2025年第一季度 – 48名入组受试者 × 每人5,000美元",
            vendor="临床中心付款",
            invoice_number="CLIN-STIP-Q1-2025-003",
            tx_date=date(2025, 3, 31),
            approved_by="哈洛女士（Jennifer Harlow）",
        ),
        # 10. 质量控制批次检测 – 药品生产部
        dict(
            budget=bk("DRUG-MFG", "质量控制"),
            project=projects["OMC-2001"],
            tx_type="Actual",
            amount=1_800_000.0,
            description="GMP放行检测及质控批次分析 – OMC-2001三期临床供应",
            vendor="欧陆芬生物制药产品检测",
            invoice_number="EUR-2025-QC-0445",
            tx_date=date(2025, 5, 31),
            approved_by="金女士（Patricia Kim）",
        ),
        # 11. IT系统更新节余（延迟）– 行政管理部（仅600K已承诺，210万延期）
        dict(
            budget=bk("G-AND-A", "IT系统"),
            project=None,
            tx_type="Commitment",
            amount=600_000.0,
            description=(
                "Veeva Vault ERP部分承诺付款 – 第一阶段实施预付款；"
                "全款210万美元延至2025年Q3，待合同签署"
            ),
            vendor="威凡系统（Veeva Systems）",
            invoice_number="VEEVA-2025-COMMIT-001",
            tx_date=date(2025, 6, 1),
            approved_by="奥卡福先生（Robert Okafor）",
        ),
        # 12. CRO里程碑付款 – OMC-2001三期入组达标
        dict(
            budget=bk("CARD-RD", "CRO合同"),
            project=projects["OMC-2001"],
            tx_type="Actual",
            amount=3_200_000.0,
            description="科文斯CRO里程碑付款 – OMC-2001三期入组达到50%里程碑",
            vendor="科文斯（Labcorp Drug Development）",
            invoice_number="CVN-2025-MILE-0023",
            tx_date=date(2025, 6, 15),
            approved_by="韦博士（Marcus Webb）",
        ),
        # 13. 肿瘤研发部第二季度人员薪酬
        dict(
            budget=bk("ONC-RD", "人员薪酬"),
            project=None,
            tx_type="Actual",
            amount=5_400_000.0,
            description="肿瘤研发部2025年第二季度人员薪酬 – 42名全职员工（科学家、项目经理、生物统计师）",
            vendor="内部薪酬",
            invoice_number="HR-ONC-Q2-2025",
            tx_date=date(2025, 6, 30),
            approved_by="陈博士（Sarah Chen）",
        ),
        # 14. 生产部质量审查
        dict(
            budget=bk("DRUG-MFG", "质量控制"),
            project=projects["OMC-2001"],
            tx_type="Actual",
            amount=850_000.0,
            description="上市前GMP检查准备审计及FDA模拟检查 – OMC-2001生产基地",
            vendor="法玛莱克斯有限公司（PharmaLex GmbH）",
            invoice_number="PLX-2025-GMP-0078",
            tx_date=date(2025, 6, 20),
            approved_by="金女士（Patricia Kim）",
        ),
        # 15. OMC-1001剩余CRO预测费用（承诺类型）
        dict(
            budget=bk("ONC-RD", "CRO合同"),
            project=projects["OMC-1001"],
            tx_type="Commitment",
            amount=6_500_000.0,
            description=(
                "OMC-1001剩余二期CRO承诺付款 – IQVIA变更单，用于延长入组期及"
                "4家备用中心激活（2025年下半年）"
            ),
            vendor="艾昆纬（IQVIA）",
            invoice_number="IQV-2025-CO-OMC1001-H2",
            tx_date=date(2025, 7, 1),
            approved_by="陈博士（Sarah Chen）",
        ),
    ]

    for t in tx_data:
        obj = Transaction(
            budget_id=t["budget"].id,
            project_id=t["project"].id if t["project"] else None,
            transaction_type=t["tx_type"],
            amount=t["amount"],
            description=t["description"],
            vendor=t["vendor"],
            invoice_number=t["invoice_number"],
            transaction_date=t["tx_date"],
            approved_by=t["approved_by"],
        )
        db.add(obj)
    db.flush()

    # ------------------------------------------------------------------ #
    # 6. Budget Alerts  (3)
    # ------------------------------------------------------------------ #
    alert_data = [
        dict(
            budget=bk("ONC-RD", "设备采购"),
            alert_type="Overspend",
            severity="High",
            message=(
                "设备采购超出预算19.4%（实际$740万 vs 计划$620万），"
                "赛默飞非预算仪器采购所致"
            ),
        ),
        dict(
            budget=bk("REG-AFF", "咨询顾问"),
            alert_type="Overspend",
            severity="High",
            message=(
                "咨询顾问费超出预算40.0%（实际$490万 vs 计划$350万），"
                "FDA问询响应需外部法律支持"
            ),
        ),
        dict(
            budget=bk("G-AND-A", "IT系统"),
            alert_type="UnderUtilization",
            severity="Medium",
            message=(
                "IT系统预算闲置65.6%（实际$110万 vs 计划$320万），"
                "ERP迁移项目延期至Q3"
            ),
        ),
    ]

    for a in alert_data:
        obj = BudgetAlert(
            budget_id=a["budget"].id,
            alert_type=a["alert_type"],
            severity=a["severity"],
            message=a["message"],
            is_resolved=False,
        )
        db.add(obj)

    db.commit()

    logger.info(
        "Seed complete: 1 fiscal year, %d departments, %d budgets, %d projects, "
        "%d transactions, %d alerts",
        len(depts),
        len(budgets),
        len(projects),
        len(tx_data),
        len(alert_data),
    )

    return {
        "departments": len(depts),
        "budgets": len(budgets),
        "projects": len(projects),
        "transactions": len(tx_data),
        "alerts": len(alert_data),
    }
