import json
import os
import threading
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import SessionLocal, get_db
from backend.models import AIAnalysisResult, BudgetAlert
from backend.schemas import AIAnalysisResultOut, APIResponse, BudgetAlertOut

router = APIRouter(prefix="/api/ai", tags=["ai_analysis"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _demo_result(analysis_type: str) -> dict:
    """Return a rich mock analysis result from crew.py DEMO_RESULTS."""
    try:
        from backend.agents.crew import DEMO_RESULTS  # type: ignore
        result = DEMO_RESULTS.get(analysis_type, {})
        result["generated_at"] = datetime.utcnow().isoformat()
        return result
    except Exception:
        return {
            "demo": True,
            "analysis_type": analysis_type,
            "findings": ["Demo mode: set ANTHROPIC_API_KEY for live AI analysis."],
            "generated_at": datetime.utcnow().isoformat(),
        }


def _run_crew_background(analysis_type: str, context_data: dict, result_id: int):
    """Run the AI crew in a background thread. Updates the AIAnalysisResult record on completion."""
    db = SessionLocal()
    try:
        result_row = db.execute(
            select(AIAnalysisResult).where(AIAnalysisResult.id == result_id)
        ).scalar_one_or_none()
        if result_row is None:
            return

        # Always delegate to crew.py — it handles both demo and live mode
        try:
            from backend.agents.crew import run_analysis_crew, DEMO_RESULTS  # type: ignore
            has_key = os.getenv("QWEN_API_KEY","").strip() or os.getenv("ANTHROPIC_API_KEY","").strip()
            if not has_key:
                # Demo mode: use rich DEMO_RESULTS directly
                mock = dict(DEMO_RESULTS.get(analysis_type, {}))
                mock["generated_at"] = datetime.utcnow().isoformat()
                result_row.status = "complete"
                result_row.result_json = json.dumps(mock)
                result_row.summary = mock.get("summary", "Demo analysis complete.")
            else:
                run_analysis_crew(analysis_type, context_data, result_id)
                # crew.py already updated the record; re-read status
                db.expire(result_row)
        except Exception as exc:
            result_row.status = "error"
            result_row.result_json = json.dumps({"error": str(exc)})
            result_row.summary = f"Analysis failed: {exc}"

        db.commit()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

class AnalysisRequest(dict):
    """Allow arbitrary JSON body via dict subclass."""


from pydantic import BaseModel


class AnalysisRequestBody(BaseModel):
    department_id: Optional[int] = None
    fiscal_year_id: int
    project_id: Optional[int] = None


@router.post("/analyze/{analysis_type}", status_code=status.HTTP_202_ACCEPTED)
def trigger_analysis(
    analysis_type: str,
    body: AnalysisRequestBody,
    db: Session = Depends(get_db),
):
    """
    Create an AIAnalysisResult with status='processing', kick off crew in a background
    thread, and immediately return 202 with the result_id so the client can poll.
    """
    # Determine scope
    if body.department_id is not None:
        scope_type = "department"
        scope_id = body.department_id
    elif body.project_id is not None:
        scope_type = "project"
        scope_id = body.project_id
    else:
        scope_type = "company"
        scope_id = None

    result_row = AIAnalysisResult(
        analysis_type=analysis_type,
        scope_type=scope_type,
        scope_id=scope_id,
        fiscal_year_id=body.fiscal_year_id,
        status="processing",
        triggered_by="api",
    )
    db.add(result_row)
    db.commit()
    db.refresh(result_row)

    context_data = {
        "analysis_type": analysis_type,
        "department_id": body.department_id,
        "fiscal_year_id": body.fiscal_year_id,
        "project_id": body.project_id,
        "scope_type": scope_type,
        "scope_id": scope_id,
    }

    thread = threading.Thread(
        target=_run_crew_background,
        args=(analysis_type, context_data, result_row.id),
        daemon=True,
    )
    thread.start()

    return JSONResponse(
        status_code=status.HTTP_202_ACCEPTED,
        content={
            "data": {"result_id": result_row.id, "status": "processing"},
            "message": "Analysis triggered. Poll GET /api/ai/results/{id} for status.",
            "status": "accepted",
        },
    )


@router.get("/results", response_model=APIResponse[List[AIAnalysisResultOut]])
def list_results(
    analysis_type: Optional[str] = Query(None),
    scope_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(AIAnalysisResult)
    if analysis_type is not None:
        stmt = stmt.where(AIAnalysisResult.analysis_type == analysis_type)
    if scope_type is not None:
        stmt = stmt.where(AIAnalysisResult.scope_type == scope_type)
    rows = db.execute(stmt.order_by(AIAnalysisResult.created_at.desc())).scalars().all()
    return APIResponse(data=rows, message="Analysis results retrieved successfully")


@router.get("/results/{result_id}", response_model=APIResponse[AIAnalysisResultOut])
def get_result(result_id: int, db: Session = Depends(get_db)):
    row = db.execute(
        select(AIAnalysisResult).where(AIAnalysisResult.id == result_id)
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Analysis result {result_id} not found")
    return APIResponse(data=row, message="Analysis result retrieved successfully")


@router.get("/alerts", response_model=APIResponse[List[BudgetAlertOut]])
def list_alerts(
    severity: Optional[str] = Query(None),
    is_resolved: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(BudgetAlert)
    if severity is not None:
        stmt = stmt.where(BudgetAlert.severity == severity)
    if is_resolved is not None:
        stmt = stmt.where(BudgetAlert.is_resolved == is_resolved)
    rows = db.execute(stmt.order_by(BudgetAlert.created_at.desc())).scalars().all()
    return APIResponse(data=rows, message="Budget alerts retrieved successfully")
