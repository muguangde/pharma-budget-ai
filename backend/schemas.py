from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Generic API response wrapper
# ---------------------------------------------------------------------------

class APIResponse(BaseModel, Generic[T]):
    data: T
    message: str = ""
    status: str = "success"


# ---------------------------------------------------------------------------
# Department
# ---------------------------------------------------------------------------

class DepartmentCreate(BaseModel):
    name: str
    code: str
    category: str
    head_name: Optional[str] = None


class DepartmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    category: str
    head_name: Optional[str] = None
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# FiscalYear
# ---------------------------------------------------------------------------

class FiscalYearCreate(BaseModel):
    year: int
    is_active: bool = False
    start_date: date
    end_date: date


class FiscalYearOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    year: int
    is_active: bool
    start_date: date
    end_date: date


# ---------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------

class BudgetCreate(BaseModel):
    department_id: int
    fiscal_year_id: int
    category: str
    allocated_amount: float
    committed_amount: float = 0.0
    actual_spent: float = 0.0
    notes: Optional[str] = None


class BudgetUpdate(BaseModel):
    allocated_amount: Optional[float] = None
    committed_amount: Optional[float] = None
    actual_spent: Optional[float] = None
    notes: Optional[str] = None


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int
    fiscal_year_id: int
    category: str
    allocated_amount: float
    committed_amount: float
    actual_spent: float
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class BudgetSummary(BaseModel):
    total_allocated: float
    total_committed: float
    total_actual: float
    utilization_pct: float
    by_department: List[Dict[str, Any]]
    by_category: List[Dict[str, Any]]


class VarianceReport(BaseModel):
    department_name: str
    category: str
    allocated: float
    actual: float
    variance_usd: float
    variance_pct: float


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------

class ProjectCreate(BaseModel):
    name: str
    code: Optional[str] = None
    department_id: int
    phase: Optional[str] = None
    therapeutic_area: Optional[str] = None
    start_date: Optional[date] = None
    expected_end_date: Optional[date] = None
    total_budget: Optional[float] = None
    status: str = "Active"
    risk_level: str = "Medium"


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    phase: Optional[str] = None
    therapeutic_area: Optional[str] = None
    start_date: Optional[date] = None
    expected_end_date: Optional[date] = None
    total_budget: Optional[float] = None
    status: Optional[str] = None
    risk_level: Optional[str] = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: Optional[str] = None
    department_id: int
    phase: Optional[str] = None
    therapeutic_area: Optional[str] = None
    start_date: Optional[date] = None
    expected_end_date: Optional[date] = None
    total_budget: Optional[float] = None
    status: str
    risk_level: str
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------

class TransactionCreate(BaseModel):
    budget_id: int
    project_id: Optional[int] = None
    transaction_type: str  # Actual, Commitment, Forecast
    amount: float
    description: str
    vendor: Optional[str] = None
    invoice_number: Optional[str] = None
    transaction_date: date
    approved_by: Optional[str] = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    budget_id: int
    project_id: Optional[int] = None
    transaction_type: str
    amount: float
    description: str
    vendor: Optional[str] = None
    invoice_number: Optional[str] = None
    transaction_date: date
    approved_by: Optional[str] = None
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# AIAnalysisResult
# ---------------------------------------------------------------------------

class AIAnalysisResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_type: str
    scope_type: Optional[str] = None
    scope_id: Optional[int] = None
    fiscal_year_id: Optional[int] = None
    status: str
    result_json: Optional[str] = None
    summary: Optional[str] = None
    created_at: Optional[datetime] = None
    triggered_by: Optional[str] = None


# ---------------------------------------------------------------------------
# BudgetAlert
# ---------------------------------------------------------------------------

class BudgetAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    budget_id: int
    alert_type: Optional[str] = None
    severity: Optional[str] = None
    message: str
    is_resolved: bool
    created_at: Optional[datetime] = None
