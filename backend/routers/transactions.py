from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Budget, Transaction
from backend.schemas import APIResponse, TransactionCreate, TransactionOut

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


def _apply_budget_update(budget: Budget, transaction_type: str, amount: float, reverse: bool = False):
    """Update budget actual_spent or committed_amount based on transaction type.
    Pass reverse=True to undo a previously applied update."""
    delta = -amount if reverse else amount
    if transaction_type == "Actual":
        budget.actual_spent = (budget.actual_spent or 0.0) + delta
    elif transaction_type == "Commitment":
        budget.committed_amount = (budget.committed_amount or 0.0) + delta


@router.get("/", response_model=APIResponse[List[TransactionOut]])
def list_transactions(
    budget_id: Optional[int] = Query(None),
    project_id: Optional[int] = Query(None),
    type: Optional[str] = Query(None, alias="type"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Transaction)
    if budget_id is not None:
        stmt = stmt.where(Transaction.budget_id == budget_id)
    if project_id is not None:
        stmt = stmt.where(Transaction.project_id == project_id)
    if type is not None:
        stmt = stmt.where(Transaction.transaction_type == type)
    if start_date is not None:
        stmt = stmt.where(Transaction.transaction_date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Transaction.transaction_date <= end_date)
    rows = db.execute(stmt.order_by(Transaction.transaction_date.desc())).scalars().all()
    return APIResponse(data=rows, message="Transactions retrieved successfully")


@router.get("/{txn_id}", response_model=APIResponse[TransactionOut])
def get_transaction(txn_id: int, db: Session = Depends(get_db)):
    txn = db.execute(select(Transaction).where(Transaction.id == txn_id)).scalar_one_or_none()
    if txn is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Transaction {txn_id} not found")
    return APIResponse(data=txn, message="Transaction retrieved successfully")


@router.post("/", response_model=APIResponse[TransactionOut], status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    budget = db.execute(select(Budget).where(Budget.id == payload.budget_id)).scalar_one_or_none()
    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Budget {payload.budget_id} not found",
        )

    txn = Transaction(**payload.model_dump())
    db.add(txn)

    # Update budget totals
    _apply_budget_update(budget, payload.transaction_type, payload.amount)

    db.commit()
    db.refresh(txn)
    return APIResponse(data=txn, message="Transaction created successfully")


@router.delete("/{txn_id}", response_model=APIResponse[dict])
def delete_transaction(txn_id: int, db: Session = Depends(get_db)):
    txn = db.execute(select(Transaction).where(Transaction.id == txn_id)).scalar_one_or_none()
    if txn is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Transaction {txn_id} not found")

    budget = db.execute(select(Budget).where(Budget.id == txn.budget_id)).scalar_one_or_none()
    if budget is not None:
        _apply_budget_update(budget, txn.transaction_type, txn.amount, reverse=True)

    db.delete(txn)
    db.commit()
    return APIResponse(data={"deleted_id": txn_id}, message="Transaction deleted and budget reversed successfully")
