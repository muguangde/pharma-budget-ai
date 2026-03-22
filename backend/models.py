from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, Date, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from backend.database import Base


class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    category = Column(String(50), nullable=False)  # R&D, Clinical, Regulatory, Manufacturing, Commercial, G&A
    head_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    budgets = relationship("Budget", back_populates="department")
    projects = relationship("Project", back_populates="department")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "code": self.code,
                "category": self.category, "head_name": self.head_name}


class FiscalYear(Base):
    __tablename__ = "fiscal_years"
    id = Column(Integer, primary_key=True, autoincrement=True)
    year = Column(Integer, nullable=False, unique=True)
    is_active = Column(Boolean, default=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    budgets = relationship("Budget", back_populates="fiscal_year")
    analysis_results = relationship("AIAnalysisResult", back_populates="fiscal_year")

    def to_dict(self):
        return {"id": self.id, "year": self.year, "is_active": self.is_active,
                "start_date": str(self.start_date), "end_date": str(self.end_date)}


class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    fiscal_year_id = Column(Integer, ForeignKey("fiscal_years.id"), nullable=False)
    category = Column(String(50), nullable=False)
    allocated_amount = Column(Float, nullable=False, default=0.0)
    committed_amount = Column(Float, default=0.0)
    actual_spent = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    __table_args__ = (UniqueConstraint("department_id", "fiscal_year_id", "category"),)

    department = relationship("Department", back_populates="budgets")
    fiscal_year = relationship("FiscalYear", back_populates="budgets")
    transactions = relationship("Transaction", back_populates="budget")
    alerts = relationship("BudgetAlert", back_populates="budget")

    def to_dict(self):
        return {
            "id": self.id, "department_id": self.department_id,
            "fiscal_year_id": self.fiscal_year_id, "category": self.category,
            "allocated_amount": self.allocated_amount, "committed_amount": self.committed_amount,
            "actual_spent": self.actual_spent, "notes": self.notes,
            "department_name": self.department.name if self.department else None,
            "variance": self.allocated_amount - self.actual_spent,
            "variance_pct": round((self.allocated_amount - self.actual_spent) / self.allocated_amount * 100, 1)
            if self.allocated_amount else 0,
        }


class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    code = Column(String(50), unique=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    phase = Column(String(50))  # Preclinical, Phase I, Phase II, Phase III, NDA/BLA, Approved, Discontinued
    therapeutic_area = Column(String(100))
    start_date = Column(Date)
    expected_end_date = Column(Date)
    total_budget = Column(Float)
    status = Column(String(20), default="Active")
    risk_level = Column(String(10), default="Medium")  # Low, Medium, High
    created_at = Column(DateTime, default=datetime.utcnow)

    department = relationship("Department", back_populates="projects")
    transactions = relationship("Transaction", back_populates="project")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "code": self.code,
            "department_id": self.department_id, "phase": self.phase,
            "therapeutic_area": self.therapeutic_area,
            "start_date": str(self.start_date) if self.start_date else None,
            "expected_end_date": str(self.expected_end_date) if self.expected_end_date else None,
            "total_budget": self.total_budget, "status": self.status, "risk_level": self.risk_level,
            "department_name": self.department.name if self.department else None,
        }


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    budget_id = Column(Integer, ForeignKey("budgets.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    transaction_type = Column(String(20), nullable=False)  # Actual, Commitment, Forecast
    amount = Column(Float, nullable=False)
    description = Column(String(500), nullable=False)
    vendor = Column(String(200))
    invoice_number = Column(String(100))
    transaction_date = Column(Date, nullable=False)
    approved_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    budget = relationship("Budget", back_populates="transactions")
    project = relationship("Project", back_populates="transactions")

    def to_dict(self):
        return {
            "id": self.id, "budget_id": self.budget_id, "project_id": self.project_id,
            "transaction_type": self.transaction_type, "amount": self.amount,
            "description": self.description, "vendor": self.vendor,
            "invoice_number": self.invoice_number,
            "transaction_date": str(self.transaction_date),
            "approved_by": self.approved_by,
        }


class AIAnalysisResult(Base):
    __tablename__ = "ai_analysis_results"
    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_type = Column(String(50), nullable=False)  # variance, forecast, compliance, optimization, risk
    scope_type = Column(String(20))  # department, project, company
    scope_id = Column(Integer, nullable=True)
    fiscal_year_id = Column(Integer, ForeignKey("fiscal_years.id"), nullable=True)
    status = Column(String(20), default="processing")  # processing, complete, error
    result_json = Column(Text)
    summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    triggered_by = Column(String(100), default="system")

    fiscal_year = relationship("FiscalYear", back_populates="analysis_results")

    def to_dict(self):
        import json
        return {
            "id": self.id, "analysis_type": self.analysis_type,
            "scope_type": self.scope_type, "scope_id": self.scope_id,
            "fiscal_year_id": self.fiscal_year_id, "status": self.status,
            "result_json": json.loads(self.result_json) if self.result_json else None,
            "summary": self.summary,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class BudgetAlert(Base):
    __tablename__ = "budget_alerts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    budget_id = Column(Integer, ForeignKey("budgets.id"), nullable=False)
    alert_type = Column(String(50))  # Overspend, UnderUtilization, ForecastRisk, ComplianceFlag
    severity = Column(String(10))    # Low, Medium, High, Critical
    message = Column(Text, nullable=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    budget = relationship("Budget", back_populates="alerts")

    def to_dict(self):
        return {
            "id": self.id, "budget_id": self.budget_id, "alert_type": self.alert_type,
            "severity": self.severity, "message": self.message, "is_resolved": self.is_resolved,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
