from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Department
from backend.schemas import APIResponse, DepartmentCreate, DepartmentOut

router = APIRouter(prefix="/api/departments", tags=["departments"])


@router.get("/", response_model=APIResponse[List[DepartmentOut]])
def list_departments(db: Session = Depends(get_db)):
    rows = db.execute(select(Department).order_by(Department.name)).scalars().all()
    return APIResponse(data=rows, message="Departments retrieved successfully")


@router.get("/{dept_id}", response_model=APIResponse[DepartmentOut])
def get_department(dept_id: int, db: Session = Depends(get_db)):
    dept = db.execute(select(Department).where(Department.id == dept_id)).scalar_one_or_none()
    if dept is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Department {dept_id} not found")
    return APIResponse(data=dept, message="Department retrieved successfully")


@router.post("/", response_model=APIResponse[DepartmentOut], status_code=status.HTTP_201_CREATED)
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db)):
    existing = db.execute(
        select(Department).where(Department.code == payload.code)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Department with code '{payload.code}' already exists",
        )
    dept = Department(**payload.model_dump())
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return APIResponse(data=dept, message="Department created successfully")


@router.put("/{dept_id}", response_model=APIResponse[DepartmentOut])
def update_department(dept_id: int, payload: DepartmentCreate, db: Session = Depends(get_db)):
    dept = db.execute(select(Department).where(Department.id == dept_id)).scalar_one_or_none()
    if dept is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Department {dept_id} not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(dept, field, value)
    db.commit()
    db.refresh(dept)
    return APIResponse(data=dept, message="Department updated successfully")
