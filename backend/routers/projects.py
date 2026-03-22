from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Budget, Project, Transaction
from backend.schemas import APIResponse, ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("/", response_model=APIResponse[List[ProjectOut]])
def list_projects(
    dept_id: Optional[int] = Query(None),
    phase: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    therapeutic_area: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Project)
    if dept_id is not None:
        stmt = stmt.where(Project.department_id == dept_id)
    if phase is not None:
        stmt = stmt.where(Project.phase == phase)
    if status is not None:
        stmt = stmt.where(Project.status == status)
    if therapeutic_area is not None:
        stmt = stmt.where(Project.therapeutic_area == therapeutic_area)
    rows = db.execute(stmt.order_by(Project.name)).scalars().all()
    return APIResponse(data=rows, message="Projects retrieved successfully")


@router.get("/{project_id}/spend", response_model=APIResponse[List[Dict[str, Any]]])
def get_project_spend(project_id: int, db: Session = Depends(get_db)):
    project = db.execute(select(Project).where(Project.id == project_id)).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    # Fetch all transactions for this project with their budgets
    txns = db.execute(
        select(Transaction).where(Transaction.project_id == project_id)
    ).scalars().all()

    # Group by budget category
    category_totals: Dict[str, float] = {}
    for txn in txns:
        budget = db.execute(select(Budget).where(Budget.id == txn.budget_id)).scalar_one_or_none()
        cat = budget.category if budget else "Unknown"
        category_totals[cat] = category_totals.get(cat, 0.0) + txn.amount

    result = [{"category": cat, "total_spent": total} for cat, total in category_totals.items()]
    return APIResponse(data=result, message="Project spend retrieved successfully")


@router.get("/{project_id}", response_model=APIResponse[ProjectOut])
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.execute(select(Project).where(Project.id == project_id)).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    return APIResponse(data=project, message="Project retrieved successfully")


@router.post("/", response_model=APIResponse[ProjectOut], status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(**payload.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return APIResponse(data=project, message="Project created successfully")


@router.put("/{project_id}", response_model=APIResponse[ProjectOut])
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    project = db.execute(select(Project).where(Project.id == project_id)).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return APIResponse(data=project, message="Project updated successfully")
