import uvicorn
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.database import get_db, init_db
from backend.routers import ai_analysis, budgets, departments, projects, transactions

app = FastAPI(
    title="Pharma Budget AI",
    description="AI-powered pharmaceutical budget management system",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# CORS — allow all origins for local development
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(departments.router)
app.include_router(budgets.router)
app.include_router(transactions.router)
app.include_router(projects.router)
app.include_router(ai_analysis.router)


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
@app.on_event("startup")
def on_startup():
    init_db()


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/health", tags=["system"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        db_status = "error"
    return {"status": "ok", "db": db_status}


# ---------------------------------------------------------------------------
# Seed endpoint
# ---------------------------------------------------------------------------
@app.post("/api/seed", tags=["system"])
def seed_database(db: Session = Depends(get_db)):
    try:
        from backend.seed_data import seed_all  # type: ignore
        counts = seed_all(db)
        return {"status": "success", "message": "Database seeded successfully", "counts": counts}
    except ImportError:
        return {
            "status": "skipped",
            "message": "backend.seed_data module not found — create it to enable seeding",
            "counts": {},
        }
    except Exception as exc:
        return {"status": "error", "message": str(exc), "counts": {}}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
