from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Budget, Department
from backend.schemas import (
    APIResponse,
    BudgetCreate,
    BudgetOut,
    BudgetSummary,
    BudgetUpdate,
    VarianceReport,
)

router = APIRouter(prefix="/api/budgets", tags=["budgets"])


@router.get("/summary", response_model=APIResponse[BudgetSummary])
def get_budget_summary(
    year_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Budget)
    if year_id is not None:
        stmt = stmt.where(Budget.fiscal_year_id == year_id)
    budgets = db.execute(stmt).scalars().all()

    total_allocated = sum(b.allocated_amount for b in budgets)
    total_committed = sum(b.committed_amount for b in budgets)
    total_actual = sum(b.actual_spent for b in budgets)
    utilization_pct = round(total_actual / total_allocated * 100, 2) if total_allocated else 0.0

    # Group by department
    dept_map: dict = {}
    for b in budgets:
        dept_id = b.department_id
        if dept_id not in dept_map:
            dept = db.execute(select(Department).where(Department.id == dept_id)).scalar_one_or_none()
            dept_map[dept_id] = {
                "department_id": dept_id,
                "department_name": dept.name if dept else str(dept_id),
                "allocated": 0.0,
                "committed": 0.0,
                "actual": 0.0,
            }
        dept_map[dept_id]["allocated"] += b.allocated_amount
        dept_map[dept_id]["committed"] += b.committed_amount
        dept_map[dept_id]["actual"] += b.actual_spent

    # Group by category
    cat_map: dict = {}
    for b in budgets:
        cat = b.category
        if cat not in cat_map:
            cat_map[cat] = {"category": cat, "allocated": 0.0, "committed": 0.0, "actual": 0.0}
        cat_map[cat]["allocated"] += b.allocated_amount
        cat_map[cat]["committed"] += b.committed_amount
        cat_map[cat]["actual"] += b.actual_spent

    summary = BudgetSummary(
        total_allocated=total_allocated,
        total_committed=total_committed,
        total_actual=total_actual,
        utilization_pct=utilization_pct,
        by_department=list(dept_map.values()),
        by_category=list(cat_map.values()),
    )
    return APIResponse(data=summary, message="Budget summary retrieved successfully")


@router.get("/variance", response_model=APIResponse[List[VarianceReport]])
def get_variance_report(
    year_id: Optional[int] = Query(None),
    dept_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Budget)
    if year_id is not None:
        stmt = stmt.where(Budget.fiscal_year_id == year_id)
    if dept_id is not None:
        stmt = stmt.where(Budget.department_id == dept_id)
    budgets = db.execute(stmt).scalars().all()

    reports: List[VarianceReport] = []
    for b in budgets:
        if b.allocated_amount == 0:
            continue
        variance_usd = b.allocated_amount - b.actual_spent
        variance_pct = abs(variance_usd) / b.allocated_amount * 100
        if abs(variance_usd) / b.allocated_amount > 0.05:
            dept = db.execute(select(Department).where(Department.id == b.department_id)).scalar_one_or_none()
            reports.append(
                VarianceReport(
                    department_name=dept.name if dept else str(b.department_id),
                    category=b.category,
                    allocated=b.allocated_amount,
                    actual=b.actual_spent,
                    variance_usd=variance_usd,
                    variance_pct=round(variance_pct, 2),
                )
            )
    return APIResponse(data=reports, message="Variance report retrieved successfully")


@router.get("/", response_model=APIResponse[List[BudgetOut]])
def list_budgets(
    dept_id: Optional[int] = Query(None),
    year_id: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Budget)
    if dept_id is not None:
        stmt = stmt.where(Budget.department_id == dept_id)
    if year_id is not None:
        stmt = stmt.where(Budget.fiscal_year_id == year_id)
    if category is not None:
        stmt = stmt.where(Budget.category == category)
    rows = db.execute(stmt.order_by(Budget.id)).scalars().all()
    return APIResponse(data=rows, message="Budgets retrieved successfully")


@router.get("/{budget_id}", response_model=APIResponse[BudgetOut])
def get_budget(budget_id: int, db: Session = Depends(get_db)):
    budget = db.execute(select(Budget).where(Budget.id == budget_id)).scalar_one_or_none()
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Budget {budget_id} not found")
    return APIResponse(data=budget, message="Budget retrieved successfully")


@router.post("/", response_model=APIResponse[BudgetOut], status_code=status.HTTP_201_CREATED)
def create_budget(payload: BudgetCreate, db: Session = Depends(get_db)):
    budget = Budget(**payload.model_dump())
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return APIResponse(data=budget, message="Budget created successfully")


@router.put("/{budget_id}", response_model=APIResponse[BudgetOut])
def update_budget(budget_id: int, payload: BudgetUpdate, db: Session = Depends(get_db)):
    budget = db.execute(select(Budget).where(Budget.id == budget_id)).scalar_one_or_none()
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Budget {budget_id} not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(budget, field, value)
    db.commit()
    db.refresh(budget)
    return APIResponse(data=budget, message="Budget updated successfully")
