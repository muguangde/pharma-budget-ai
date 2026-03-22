# PharmaBudget AI — Technical Document

> Version 1.0 · Generated 2026-03-21 · OMC v4.9.0

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Technology Stack](#2-technology-stack)
3. [Database Design](#3-database-design)
4. [API Reference](#4-api-reference)
5. [CrewAI Agent Architecture](#5-crewai-agent-architecture)
6. [Frontend Architecture](#6-frontend-architecture)
7. [OMC Multi-Agent Development Pipeline](#7-omc-multi-agent-development-pipeline)
8. [Security Considerations](#8-security-considerations)
9. [Deployment Guide](#9-deployment-guide)
10. [Testing](#10-testing)
11. [Configuration Reference](#11-configuration-reference)

---

## 1. Architecture Overview

### System Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                                    │
│                                                                         │
│   Browser  ──────────────►  Streamlit (port 8501)                      │
│                              frontend/app.py                            │
│                              frontend/pages/*.py                        │
│                              frontend/utils/api_client.py               │
└─────────────────────────┬───────────────────────────────────────────────┘
                          │  httpx   HTTP/REST
                          │  (GET / POST / PUT / DELETE)
                          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         API LAYER                                       │
│                                                                         │
│   FastAPI (port 8000)                                                   │
│   backend/main.py   ──  CORS middleware, lifespan startup               │
│   backend/routers/                                                      │
│     departments.py  ─── /api/departments/                               │
│     budgets.py      ─── /api/budgets/                                   │
│     transactions.py ─── /api/transactions/                              │
│     projects.py     ─── /api/projects/                                  │
│     ai_analysis.py  ─── /api/ai/                                        │
└─────────────┬───────────────────────────┬───────────────────────────────┘
              │  SQLAlchemy ORM            │  threading.Thread (daemon)
              ▼                            ▼
┌─────────────────────────┐  ┌────────────────────────────────────────────┐
│     DATA LAYER          │  │            AI LAYER                        │
│                         │  │                                            │
│   SQLite (dev)          │  │  backend/agents/crew.py                    │
│   data/pharma_budget.db │  │    schedule_crew_run()                     │
│                         │  │    run_analysis_crew()                     │
│   6 ORM models          │  │    DEMO_RESULTS (no-key fallback)          │
│   (models.py)           │  │                                            │
│                         │  │  backend/agents/agent_definitions.py       │
│   PostgreSQL-ready:     │  │    5 CrewAI Agent factories                │
│   change DATABASE_URL   │  │    (claude-sonnet-4-5-20251001)            │
│                         │  │                                            │
└─────────────────────────┘  │  ThreadPoolExecutor(max_workers=3)         │
                             │                                            │
                             │         ▼  (when ANTHROPIC_API_KEY set)    │
                             │  Anthropic API                             │
                             │  claude-sonnet-4-5-20251001                │
                             └────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | File(s) | Responsibility |
|---|---|---|
| FastAPI app | `backend/main.py` | CORS middleware, router registration, startup hook (`init_db()`), health check, seed endpoint |
| Database layer | `backend/database.py` | SQLAlchemy engine creation, `SessionLocal` factory, `get_db()` dependency, `init_db()` schema creation |
| ORM models | `backend/models.py` | Six `DeclarativeBase` model classes, `to_dict()` helpers, relationship declarations |
| Pydantic schemas | `backend/schemas.py` | Pydantic v2 request/response models, generic `APIResponse[T]` wrapper |
| Routers | `backend/routers/` | Domain-specific CRUD and business-logic endpoints; each file is an `APIRouter` mounted under `/api/` |
| AI analysis router | `backend/routers/ai_analysis.py` | 202-async trigger pattern, background thread dispatch, result polling endpoints, alerts |
| Agent definitions | `backend/agents/agent_definitions.py` | Factory functions returning configured `crewai.Agent` instances |
| Crew runner | `backend/agents/crew.py` | `run_analysis_crew()`, `DEMO_RESULTS`, task description generation, `ThreadPoolExecutor` |
| Seed data | `backend/seed_data.py` | Deterministic demo data: 6 departments, 16 budgets, 5 projects, 15 transactions, 3 alerts |
| Streamlit entry | `frontend/app.py` | Page config, session state initialization, sidebar, homepage KPI display |
| API client | `frontend/utils/api_client.py` | httpx wrapper (`get`, `post`, `put`, `delete`), domain helpers, `poll_result()` |
| Chart factory | `frontend/utils/charts.py` | 7 Plotly figure factory functions |
| Pages | `frontend/pages/` | Six numbered Streamlit pages, each independently loading data via the API client |

### Data Flow — AI Analysis Request

```
User clicks "Run Analysis" in 5_AI_Analysis.py
    │
    ▼
api_client.trigger_analysis(analysis_type, payload)
    │  POST /api/ai/analyze/{type}  →  202 Accepted
    │  returns { result_id, status: "processing" }
    ▼
api_client.poll_result(result_id, max_wait=120)
    │  loop: GET /api/ai/results/{id}  every 2 s
    │  until status != "processing"
    │
    │  (concurrently, in background thread)
    │  _run_crew_background(analysis_type, context_data, result_id)
    │      if ANTHROPIC_API_KEY absent → DEMO_RESULTS
    │      if ANTHROPIC_API_KEY present → CrewAI Crew.kickoff()
    │      → parse JSON output (direct or code-fence fallback)
    │      → UPDATE ai_analysis_results SET status="complete"
    │
    ▼
poll_result() returns complete result dict
    │
    ▼
5_AI_Analysis.py renders structured findings
```

---

## 2. Technology Stack

| Component | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | 3.13 | Primary runtime |
| API framework | FastAPI | 0.115.5 | REST API, OpenAPI docs, dependency injection |
| ORM | SQLAlchemy | 2.0.36 | Database abstraction, model definitions, migrations |
| Database (dev) | SQLite | (stdlib) | Zero-config local persistence; file at `data/pharma_budget.db` |
| Database (prod) | PostgreSQL | any | Production target; swap via `DATABASE_URL` env var only |
| Data validation | Pydantic | v2 (bundled with FastAPI) | Request/response schemas, `APIResponse[T]` generic wrapper |
| ASGI server | Uvicorn | (FastAPI dep) | Production-grade ASGI server |
| AI orchestration | CrewAI | 0.80.0 | Multi-agent pipeline execution, `Process.sequential` |
| LLM integration | LangChain-Anthropic | 0.3.3 | `ChatAnthropic` LLM wrapper for CrewAI agents |
| LLM model | claude-sonnet-4-5-20251001 | — | Underlying language model for all 5 agents |
| HTTP client | httpx | 0.28.1 | Synchronous HTTP client used by Streamlit frontend |
| Frontend framework | Streamlit | 1.41.1 | Multi-page browser UI, session state, widgets |
| Visualization | Plotly | 5.24.1 | Interactive charts via `plotly.graph_objects` and `plotly.express` |
| Dev orchestration | OMC (oh-my-claudecode) | v4.9.0 | Multi-agent parallel build pipeline (architect, executor ×3, verifier, writer) |

---

## 3. Database Design

### Entity-Relationship Diagram

```
┌──────────────┐         ┌──────────────────┐        ┌─────────────────────┐
│ departments  │         │    fiscal_years  │        │  ai_analysis_results│
│──────────────│         │──────────────────│        │─────────────────────│
│ PK id        │         │ PK id            │        │ PK id               │
│    name      │◄──┐     │    year (unique) │◄──┐    │    analysis_type    │
│    code      │   │     │    is_active     │   │    │    scope_type       │
│    category  │   │     │    start_date    │   │    │    scope_id         │
│    head_name │   │     │    end_date      │   │    │ FK fiscal_year_id ──┘
│    created_at│   │     └──────────────────┘   │    │    status           │
└──────────────┘   │                            │    │    result_json      │
        │          │     ┌──────────────────┐   │    │    summary          │
        │          │     │     budgets      │   │    │    created_at       │
        │          │     │──────────────────│   │    │    triggered_by     │
        │          └─────┤ FK department_id │   │    └─────────────────────┘
        │                │ FK fiscal_year_id├───┘
        │                │ PK id            │
        │                │    category      │
        │                │    allocated_amt │        ┌─────────────────────┐
        │                │    committed_amt │        │   budget_alerts     │
        │                │    actual_spent  │        │─────────────────────│
        │                │    notes         │◄───────┤ FK budget_id        │
        │                │    created_at    │        │ PK id               │
        │                │    updated_at    │        │    alert_type       │
        │                │ UNIQUE(dept,fy,  │        │    severity         │
        │                │        category) │        │    message          │
        │                └────────┬─────────┘        │    is_resolved      │
        │                         │                  │    created_at       │
        │                         │                  └─────────────────────┘
        │                ┌────────▼─────────┐
        │                │   transactions   │
        │                │──────────────────│
        └────────────────┤ FK budget_id     │
                         │ FK project_id    │◄──────┐
                         │ PK id            │       │
                         │    txn_type      │       │
                         │    amount        │       │
                         │    description   │       │
                         │    vendor        │       │
                         │    invoice_no    │       │
                         │    txn_date      │       │
                         │    approved_by   │       │
                         │    created_at    │       │
                         └──────────────────┘       │
                                                    │
┌──────────────┐         ┌──────────────────┐       │
│ departments  │         │    projects      │       │
│ (see above)  │◄────────┤ FK department_id │       │
│              │         │ PK id            ├───────┘
└──────────────┘         │    name          │
                         │    code (unique) │
                         │    phase         │
                         │    therapeutic_  │
                         │      area        │
                         │    start_date    │
                         │    exp_end_date  │
                         │    total_budget  │
                         │    status        │
                         │    risk_level    │
                         │    created_at    │
                         └──────────────────┘
```

### Table Definitions

#### `departments`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `name` | VARCHAR(100) | NOT NULL, UNIQUE | Full department name |
| `code` | VARCHAR(20) | NOT NULL, UNIQUE | Short code, e.g. `ONCO-RD` |
| `category` | VARCHAR(50) | NOT NULL | R&D / Clinical / Regulatory / Manufacturing / Commercial / G&A |
| `head_name` | VARCHAR(100) | nullable | Department head display name |
| `created_at` | DATETIME | default `utcnow` | Record creation timestamp |

Relationships: one-to-many → `budgets`, one-to-many → `projects`

#### `fiscal_years`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `year` | INTEGER | NOT NULL, UNIQUE | Calendar year, e.g. `2025` |
| `is_active` | BOOLEAN | default `False` | Flags the currently active fiscal year |
| `start_date` | DATE | NOT NULL | Fiscal year start |
| `end_date` | DATE | NOT NULL | Fiscal year end |

Relationships: one-to-many → `budgets`, one-to-many → `ai_analysis_results`

#### `budgets`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `department_id` | INTEGER | FK → departments.id, NOT NULL | Owning department |
| `fiscal_year_id` | INTEGER | FK → fiscal_years.id, NOT NULL | Owning fiscal year |
| `category` | VARCHAR(50) | NOT NULL | Budget category (Personnel / CRO Contracts / Equipment / etc.) |
| `allocated_amount` | FLOAT | NOT NULL, default 0.0 | Approved budget amount (USD) |
| `committed_amount` | FLOAT | default 0.0 | Open purchase orders / commitments |
| `actual_spent` | FLOAT | default 0.0 | Posted actual expenditure |
| `notes` | TEXT | nullable | Free-text comments |
| `created_at` | DATETIME | default `utcnow` | Record creation timestamp |
| `updated_at` | DATETIME | default `utcnow`, `onupdate=utcnow` | Last modification timestamp |

Unique constraint: `(department_id, fiscal_year_id, category)` — prevents duplicate budget lines.

Computed properties (in `to_dict()`):
- `variance = allocated_amount - actual_spent`
- `variance_pct = (allocated_amount - actual_spent) / allocated_amount * 100`

Relationships: many-to-one → `departments`, many-to-one → `fiscal_years`, one-to-many → `transactions`, one-to-many → `budget_alerts`

#### `projects`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `name` | VARCHAR(200) | NOT NULL | Full project name |
| `code` | VARCHAR(50) | UNIQUE, nullable | Project code, e.g. `OMC-2001` |
| `department_id` | INTEGER | FK → departments.id, NOT NULL | Owning department |
| `phase` | VARCHAR(50) | nullable | Preclinical / Phase I / Phase II / Phase III / NDA/BLA / Approved / Discontinued |
| `therapeutic_area` | VARCHAR(100) | nullable | Oncology / Cardiology / Immunology / etc. |
| `start_date` | DATE | nullable | Project start date |
| `expected_end_date` | DATE | nullable | Planned completion date |
| `total_budget` | FLOAT | nullable | Total project budget (USD) |
| `status` | VARCHAR(20) | default `"Active"` | Active / On Hold / Completed / Discontinued |
| `risk_level` | VARCHAR(10) | default `"Medium"` | Low / Medium / High |
| `created_at` | DATETIME | default `utcnow` | Record creation timestamp |

Relationships: many-to-one → `departments`, one-to-many → `transactions`

#### `transactions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `budget_id` | INTEGER | FK → budgets.id, NOT NULL | Associated budget line |
| `project_id` | INTEGER | FK → projects.id, nullable | Associated project (optional) |
| `transaction_type` | VARCHAR(20) | NOT NULL | `Actual` / `Commitment` / `Forecast` |
| `amount` | FLOAT | NOT NULL | Transaction amount (USD) |
| `description` | VARCHAR(500) | NOT NULL | Line-item description |
| `vendor` | VARCHAR(200) | nullable | Vendor / payee name |
| `invoice_number` | VARCHAR(100) | nullable | Invoice or PO reference |
| `transaction_date` | DATE | NOT NULL | Accounting date |
| `approved_by` | VARCHAR(100) | nullable | Approver name |
| `created_at` | DATETIME | default `utcnow` | Record creation timestamp |

Relationships: many-to-one → `budgets`, many-to-one → `projects`

#### `ai_analysis_results`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `analysis_type` | VARCHAR(50) | NOT NULL | `variance` / `forecast` / `compliance` / `optimization` / `risk` |
| `scope_type` | VARCHAR(20) | nullable | `department` / `project` / `company` |
| `scope_id` | INTEGER | nullable | FK to the scoped entity (department or project id) |
| `fiscal_year_id` | INTEGER | FK → fiscal_years.id, nullable | Fiscal year context |
| `status` | VARCHAR(20) | default `"processing"` | `processing` / `complete` / `error` |
| `result_json` | TEXT | nullable | Serialized JSON string of the full agent output |
| `summary` | TEXT | nullable | Short narrative summary extracted from result |
| `created_at` | DATETIME | default `utcnow` | Analysis trigger timestamp |
| `triggered_by` | VARCHAR(100) | default `"system"` | Origin of the trigger (`api` / `system`) |

The `result_json` column stores the raw agent output. `to_dict()` deserializes it back to a Python dict using `json.loads()`.

#### `budget_alerts`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | PK, autoincrement | Surrogate key |
| `budget_id` | INTEGER | FK → budgets.id, NOT NULL | Associated budget line |
| `alert_type` | VARCHAR(50) | nullable | `Overspend` / `UnderUtilization` / `ForecastRisk` / `ComplianceFlag` |
| `severity` | VARCHAR(10) | nullable | `Low` / `Medium` / `High` / `Critical` |
| `message` | TEXT | NOT NULL | Human-readable alert message |
| `is_resolved` | BOOLEAN | default `False` | Resolution flag |
| `created_at` | DATETIME | default `utcnow` | Alert creation timestamp |

---

## 4. API Reference

All successful responses use the envelope format:

```json
{
  "data": <payload>,
  "message": "<human-readable string>",
  "status": "success"
}
```

The AI trigger endpoint returns `status: "accepted"` with HTTP 202.

### System Endpoints

| Method | Path | Request Body | Response `data` | Notes |
|---|---|---|---|---|
| GET | `/health` | — | `{"status": "ok", "db": "connected"}` | Liveness probe; executes `SELECT 1` |
| POST | `/api/seed` | — | `{"status": "success", "counts": {...}}` | Loads demo data via `seed_all(db)` |

### Departments

| Method | Path | Request Body | Response `data` | Notes |
|---|---|---|---|---|
| GET | `/api/departments/` | — | `List[DepartmentOut]` | Returns all departments |
| POST | `/api/departments/` | `DepartmentCreate` | `DepartmentOut` | Creates a new department |
| PUT | `/api/departments/{id}` | `DepartmentCreate` (partial fields allowed) | `DepartmentOut` | Updates department fields |

`DepartmentCreate` fields: `name` (str), `code` (str), `category` (str), `head_name` (str, optional)

### Budgets

| Method | Path | Query Params | Request Body | Response `data` | Notes |
|---|---|---|---|---|---|
| GET | `/api/budgets/` | `dept_id`, `year_id`, `category` | — | `List[BudgetOut]` | Filtered budget list |
| POST | `/api/budgets/` | — | `BudgetCreate` | `BudgetOut` | Creates a budget line |
| PUT | `/api/budgets/{id}` | — | `BudgetUpdate` | `BudgetOut` | Updates allocated/committed/actual amounts |
| GET | `/api/budgets/summary` | `year_id` (int) | — | `BudgetSummary` | Portfolio rollup: totals + by-department + by-category breakdowns |
| GET | `/api/budgets/variance` | `year_id`, `dept_id` | — | `List[VarianceReport]` | All budget lines with variance_usd and variance_pct |

`BudgetSummary` fields: `total_allocated`, `total_committed`, `total_actual`, `utilization_pct`, `by_department` (list), `by_category` (list)

### Transactions

| Method | Path | Query Params | Request Body | Response `data` | Notes |
|---|---|---|---|---|---|
| GET | `/api/transactions/` | `budget_id`, `project_id`, `txn_type`, `start_date`, `end_date` | — | `List[TransactionOut]` | Filtered transaction list |
| POST | `/api/transactions/` | — | `TransactionCreate` | `TransactionOut` | Records a new transaction |
| DELETE | `/api/transactions/{id}` | — | — | `{"deleted": true}` | Hard-deletes a transaction record |

`TransactionCreate` required fields: `budget_id`, `transaction_type` (Actual/Commitment/Forecast), `amount`, `description`, `transaction_date`

### Projects

| Method | Path | Query Params | Request Body | Response `data` | Notes |
|---|---|---|---|---|---|
| GET | `/api/projects/` | `dept_id`, `phase`, `status`, `risk_level` | — | `List[ProjectOut]` | Filtered project list |
| POST | `/api/projects/` | — | `ProjectCreate` | `ProjectOut` | Creates a new project |
| PUT | `/api/projects/{id}` | — | `ProjectUpdate` | `ProjectOut` | Updates project fields |
| GET | `/api/projects/{id}/spend` | — | — | `List[{category, total}]` | Aggregated spend by category for one project |

### AI Analysis

| Method | Path | Query Params | Request Body | Response `data` | HTTP Code | Notes |
|---|---|---|---|---|---|---|
| POST | `/api/ai/analyze/{analysis_type}` | — | `AnalysisRequestBody` | `{result_id, status: "processing"}` | 202 | Kicks off background analysis; poll for result |
| GET | `/api/ai/results` | `analysis_type`, `scope_type` | — | `List[AIAnalysisResultOut]` | 200 | Lists all analysis records (newest first) |
| GET | `/api/ai/results/{result_id}` | — | — | `AIAnalysisResultOut` | 200 | Single result; poll until `status != "processing"` |
| GET | `/api/ai/alerts` | `severity`, `is_resolved` | — | `List[BudgetAlertOut]` | 200 | Budget alerts with optional severity/resolution filters |

`AnalysisRequestBody` fields:
- `fiscal_year_id` (int, required)
- `department_id` (int, optional) — sets `scope_type="department"`
- `project_id` (int, optional) — sets `scope_type="project"`
- If neither is provided: `scope_type="company"`

Valid `analysis_type` path values: `variance`, `forecast`, `compliance`, `optimization`, `risk`

`AIAnalysisResultOut` fields: `id`, `analysis_type`, `scope_type`, `scope_id`, `fiscal_year_id`, `status`, `result_json` (string or null), `summary`, `created_at`, `triggered_by`

---

## 5. CrewAI Agent Architecture

### Agent Factory Pattern

All five agents are constructed via factory functions in `backend/agents/agent_definitions.py`. Each factory calls a shared `get_llm()` helper that returns a `ChatAnthropic` instance:

```python
# backend/agents/agent_definitions.py

def get_llm():
    return ChatAnthropic(
        model="claude-sonnet-4-5-20251001",
        temperature=0.1,
        max_tokens=4096,
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    )


def get_variance_analyst() -> Agent:
    return Agent(
        role="Senior Pharmaceutical Budget Variance Analyst",
        goal=(
            "Identify, quantify, and explain budget variances across pharma departments. "
            "Flag spend >10% off plan and recommend corrective actions."
        ),
        backstory=(
            "15-year pharma financial veteran (Pfizer, Roche, Novartis). Expert in clinical "
            "trial cost drivers, CRO contracts, API manufacturing costs. Communicates in "
            "CFO-ready language."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )
```

The factory pattern ensures:
- Each analysis request gets a fresh `Agent` instance with its own `ChatAnthropic` client
- LLM configuration is centralized — changing the model requires one edit in `get_llm()`
- `allow_delegation=False` prevents unexpected sub-agent spawning
- `temperature=0.1` ensures deterministic, finance-grade outputs

### Five CrewAI Agents

| Agent Factory | Role | Analytical Focus | Key Output Fields |
|---|---|---|---|
| `get_variance_analyst()` | Senior Pharmaceutical Budget Variance Analyst | Line items >10% off plan, root cause, corrective actions | `flags`, `departments_in_compliance`, `cfo_narrative`, `overall_variance_pct` |
| `get_clinical_forecaster()` | Clinical Trial Financial Planning Specialist | 3-month forward spend, enrollment S-curves, CRO milestones | `monthly_breakdown`, `enrollment_forecast`, `risks`, `forecast_3m_variance_pct` |
| `get_compliance_monitor()` | Pharmaceutical Regulatory Financial Compliance Officer | Sunshine Act, PDUFA fees, ICH E6 R2 GCP, SOX controls | `overall_score`, `score_breakdown`, `flags`, `rd_tax_credit_opportunity_usd` |
| `get_optimization_strategist()` | Pharmaceutical Portfolio Budget Optimization Expert | CRO consolidation, vendor renegotiation, budget reallocation, NPV impact | `opportunities`, `prioritization_matrix`, `portfolio_npv_improvement_usd` |
| `get_risk_assessor()` | Pharmaceutical R&D Financial Risk Assessment Specialist | PoTS, enrollment delays, competitive threats, Monte Carlo simulation | `program_risk_register`, `monte_carlo_summary`, `portfolio_risk_score` |

### DEMO_RESULTS Fallback Pattern

When `ANTHROPIC_API_KEY` is absent or empty, the system returns pre-built realistic results from the `DEMO_RESULTS` dict in `backend/agents/crew.py`. This enables full UI exploration without any API credentials:

```python
# backend/agents/crew.py  (simplified)

def run_analysis_crew(analysis_type: str, context_data: dict, result_id: int) -> None:
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()

    if not api_key:
        # Demo mode: return canned realistic data
        result = DEMO_RESULTS.get(analysis_type, {"summary": "Demo result not available."})
    else:
        # Live mode: build and run CrewAI crew
        agent = agent_factory[analysis_type]()
        task = Task(
            description=_get_task_description(analysis_type, context_data),
            agent=agent,
            expected_output="A valid JSON object containing the analysis results...",
        )
        crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=False)
        raw_output = crew.kickoff()
        result = _parse_json_output(str(raw_output))

    # Persist to database
    record.status = "complete"
    record.result_json = json.dumps(result)
    record.summary = result.get("summary", "")
    db.commit()
```

The `DEMO_RESULTS` dict contains 5 fully-populated entries matching the exact JSON schema each agent is instructed to produce. Demo data includes realistic pharmaceutical figures (actual USD amounts, FDA regulation citations, compound codes) to demonstrate the full UI without requiring live AI calls.

### Background Thread Execution Model

AI analyses run outside the FastAPI event loop to avoid blocking the ASGI server:

```python
# backend/routers/ai_analysis.py

@router.post("/analyze/{analysis_type}", status_code=status.HTTP_202_ACCEPTED)
def trigger_analysis(analysis_type: str, body: AnalysisRequestBody, db: Session = Depends(get_db)):
    # 1. Create record immediately with status="processing"
    result_row = AIAnalysisResult(
        analysis_type=analysis_type,
        scope_type=scope_type,
        fiscal_year_id=body.fiscal_year_id,
        status="processing",
        triggered_by="api",
    )
    db.add(result_row)
    db.commit()
    db.refresh(result_row)

    # 2. Spin up a daemon thread — does NOT block the event loop
    thread = threading.Thread(
        target=_run_crew_background,
        args=(analysis_type, context_data, result_row.id),
        daemon=True,
    )
    thread.start()

    # 3. Return 202 immediately with result_id for polling
    return JSONResponse(
        status_code=status.HTTP_202_ACCEPTED,
        content={"data": {"result_id": result_row.id, "status": "processing"}, ...},
    )
```

The background thread opens its own `SessionLocal()` database connection (separate from the request session), writes results to `ai_analysis_results`, and closes the session in a `finally` block. A `ThreadPoolExecutor(max_workers=3)` in `crew.py` provides an alternative dispatch path with bounded concurrency.

### JSON Output Parsing with Code-Fence Fallback

CrewAI returns a `CrewOutput` object. The raw string is parsed with a two-stage fallback:

```python
output_str = str(raw_output).strip()

try:
    result = json.loads(output_str)
except json.JSONDecodeError:
    # Try to extract JSON block from markdown code fences
    import re
    json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", output_str, re.DOTALL)
    if json_match:
        result = json.loads(json_match.group(1))
    else:
        result = {"summary": output_str, "raw_output": output_str}
```

Stage 1 handles clean JSON output. Stage 2 handles models that wrap JSON in markdown fences (` ```json ... ``` `). Stage 3 wraps any remaining plain-text output as a `summary`-keyed dict so the UI always receives a renderable result.

### Agent JSON Output Schemas

Each agent is instructed to return a specific JSON schema. Canonical key sets:

**variance**
```json
{
  "summary": "string",
  "analysis_date": "YYYY-MM-DD",
  "fiscal_year": 2025,
  "period": "Q2 YTD",
  "total_budget_reviewed_usd": 0,
  "total_actual_spent_usd": 0,
  "overall_variance_pct": 0.0,
  "flags": [
    {
      "department": "string",
      "line_item": "string",
      "budget_usd": 0,
      "actual_usd": 0,
      "variance_usd": 0,
      "variance_pct": 0.0,
      "direction": "OVERSPEND|UNDER_UTILIZATION",
      "severity": "High|Medium|Low",
      "root_cause": "string",
      "recommended_action": "string"
    }
  ],
  "departments_in_compliance": ["string"],
  "cfo_narrative": "string"
}
```

**forecast**
```json
{
  "summary": "string",
  "project": "string",
  "phase": "string",
  "forecast_period": "YYYY-MM to YYYY-MM",
  "forecast_3m_plan_usd": 0,
  "forecast_3m_projected_usd": 0,
  "forecast_3m_variance_usd": 0,
  "forecast_3m_variance_pct": 0.0,
  "monthly_breakdown": [
    {
      "month": "YYYY-MM",
      "plan_usd": 0,
      "forecast_usd": 0,
      "variance_usd": 0,
      "variance_pct": 0.0,
      "key_drivers": ["string"]
    }
  ],
  "enrollment_forecast": {"current_enrolled": 0, "target_enrollment": 0},
  "risks": [{"risk": "string", "probability": 0.0, "impact_usd": 0}],
  "recommendation": "string"
}
```

**compliance**
```json
{
  "summary": "string",
  "audit_date": "YYYY-MM-DD",
  "overall_score": 0,
  "score_breakdown": {
    "sunshine_act_compliance": 0,
    "fda_fee_management": 0,
    "gcp_financial_compliance": 0,
    "sox_internal_controls": 0,
    "rd_tax_credit_categorization": 0
  },
  "flags": [
    {
      "flag_id": "string",
      "regulation": "string",
      "severity": "High|Medium|Low",
      "title": "string",
      "detail": "string",
      "regulatory_deadline": "YYYY-MM-DD",
      "required_action": "string",
      "financial_exposure_usd": 0,
      "penalty_risk_usd": 0
    }
  ],
  "clean_areas": [{"area": "string", "score": 0, "notes": "string"}],
  "rd_tax_credit_opportunity_usd": 0,
  "rd_tax_credit_notes": "string"
}
```

**optimization**
```json
{
  "summary": "string",
  "total_savings_identified_usd": 0,
  "savings_as_pct_remaining_budget": 0.0,
  "opportunities": [
    {
      "opportunity_id": "string",
      "category": "string",
      "current_state": "string",
      "recommendation": "string",
      "savings_usd": 0,
      "savings_pct": 0.0,
      "implementation_timeline_weeks": 0,
      "complexity": "Low|Medium|High",
      "risk": "string",
      "npv_impact_usd": 0
    }
  ],
  "prioritization_matrix": {
    "quick_wins": ["string"],
    "strategic_priorities": ["string"],
    "total_90_day_savings_usd": 0
  },
  "portfolio_npv_improvement_usd": 0,
  "recommendation": "string"
}
```

**risk**
```json
{
  "summary": "string",
  "assessment_date": "YYYY-MM-DD",
  "portfolio_risk_score": 0,
  "risk_score_interpretation": "string",
  "portfolio_summary": {
    "total_pipeline_investment_usd": 0,
    "probability_adjusted_value_usd": 0,
    "value_at_risk_usd": 0,
    "expected_loss_90_day_usd": 0
  },
  "program_risk_register": [
    {
      "project_code": "string",
      "project_name": "string",
      "phase": "string",
      "risk_level": "High|Medium|Low",
      "risk_score": 0,
      "primary_risks": [
        {
          "risk_type": "string",
          "description": "string",
          "probability": 0.0,
          "financial_impact_usd": 0,
          "probability_weighted_impact_usd": 0,
          "mitigation": "string"
        }
      ],
      "total_probability_weighted_risk_usd": 0,
      "recommended_action": "string"
    }
  ],
  "monte_carlo_summary": {
    "simulations_run": 10000,
    "p10_portfolio_cost_usd": 0,
    "p50_portfolio_cost_usd": 0,
    "p90_portfolio_cost_usd": 0,
    "probability_within_budget": 0.0
  }
}
```

---

## 6. Frontend Architecture

### Streamlit Multi-Page App Structure

```
frontend/
├── app.py                  # Entry point — page config, session state, homepage KPIs
├── utils/
│   ├── api_client.py       # httpx wrapper + domain helpers + poll_result()
│   └── charts.py           # 7 Plotly factory functions
└── pages/
    ├── 1_Dashboard.py      # Real-time charts: budget vs actual, utilization donut
    ├── 2_Budgets.py        # Budget CRUD, variance report table
    ├── 3_Transactions.py   # Transaction log, filters, create/delete
    ├── 4_Projects.py       # Project list, Gantt chart, spend breakdown
    ├── 5_AI_Analysis.py    # AI trigger UI, polling spinner, structured result rendering
    └── 6_Reports.py        # Export-ready summary views
```

Streamlit's file-based routing (pages prefixed with integers) controls sidebar display order. The `PYTHONPATH` is patched in `app.py` so all pages can import from `utils/` without relative-import issues:

```python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
```

### Session State Management

Session state is initialized in `app.py` and persisted across page navigations:

```python
# app.py — session state initialization
if "fiscal_year_id" not in st.session_state:
    st.session_state.fiscal_year_id = 1      # default: FY2024
if "selected_dept" not in st.session_state:
    st.session_state.selected_dept = None    # no department filter
if "backend_ok" not in st.session_state:
    st.session_state.backend_ok = False      # connectivity flag
```

The sidebar fiscal year selector updates `st.session_state.fiscal_year_id` using a year-to-id map (`{2024: 1, 2025: 2, 2026: 3}`). All pages read `st.session_state.fiscal_year_id` to scope their API calls, creating a global filter consistent across navigation.

`selected_dept` is set by department-level drill-down widgets and consumed by budget, transaction, and AI analysis pages to pre-filter their data requests.

### API Client Pattern with Error Handling

`frontend/utils/api_client.py` provides four HTTP primitives — `get()`, `post()`, `put()`, `delete()` — each with a consistent error handling contract:

```python
def get(path: str, params: dict = None) -> dict:
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(f"{API_BASE}{path}", params=params)
            return _handle_response(resp)       # raises on 4xx/5xx
    except httpx.ConnectError:
        st.error("Cannot connect to backend...")
        return {}
    except httpx.TimeoutException:
        st.error("Request timed out.")
        return {}
    except httpx.HTTPStatusError as e:
        st.error(f"API error {e.response.status_code}: {e.response.text[:300]}")
        return {}
    except Exception as e:
        st.error(f"Unexpected error: {e}")
        return {}
```

Returning an empty dict `{}` on all error paths means callers can always safely call `.get("data", [])` without null checks. The `st.error()` calls surface user-visible error banners without raising exceptions that would break the page render.

Domain-specific helpers (e.g., `get_budget_summary()`, `get_departments()`, `trigger_analysis()`) wrap the primitives and extract the `data` field from the `APIResponse` envelope before returning to callers.

### Chart Factory Functions

All chart functions in `frontend/utils/charts.py` accept plain Python lists or dicts and return `plotly.graph_objects.Figure` instances. Empty/None inputs return a figure with a descriptive "no data" message rather than raising exceptions.

The pharma color palette used throughout:

| Constant | Hex | Usage |
|---|---|---|
| `PRIMARY` | `#1B4F72` | Bars (allocated), headings, sidebar gradient |
| `ACCENT` | `#2980B9` | Lines, secondary bars |
| `SUCCESS` | `#27AE60` | Actual spend, on-target indicators, low risk |
| `WARNING` | `#E67E22` | Committed amounts, medium risk |
| `DANGER` | `#C0392B` | Overspend, high risk, today-line on Gantt |
| `LIGHT` | `#AED6F1` | Supplementary palette entries |
| `GRAY` | `#BDC3C7` | Forecast transactions, neutral indicators |

**Chart 1: `budget_vs_actual_bar(dept_data)`**
Grouped bar chart with three series per department: Allocated (PRIMARY), Actual Spent (SUCCESS), Committed (WARNING). Labels formatted as `$XM` outside each bar. Used on Dashboard and Budgets pages.

**Chart 2: `utilization_donut(dept_data)`**
Pie/donut chart (45% hole) showing actual spend share by department. Center annotation displays portfolio-wide utilization percentage. Used on Dashboard page.

**Chart 3: `monthly_spend_line(transactions)`**
Cumulative line chart by transaction type (Actual, Commitment, Forecast), colored by type. Converts raw transaction list to month-aggregated cumulative series. Used on Dashboard and Transactions pages.

**Chart 4: `variance_heatmap(budgets)`**
Diverging heatmap (red=overspend, green=underspend) with department on the y-axis and budget category on the x-axis. Uses `pivot_table` with `aggfunc="mean"`. Cell text shows variance percentage. Used on Budgets and Reports pages.

**Chart 5: `forecast_confidence_chart(forecast_data)`**
Line chart with optional confidence band overlay. Expects `monthly_forecast` list with `predicted`, `lower_bound`, `upper_bound` columns. Degrades gracefully if confidence band fields are absent. Used on AI Analysis page for forecast results.

**Chart 6: `risk_scatter(risk_data)`**
Bubble scatter chart on a probability × impact plane. Bubble size encodes `budget_at_risk` (clamped 10-60px). Colors by `risk_level` (High=DANGER, Medium=WARNING, Low=SUCCESS). Quadrant lines at 0.5×0.5. Used on AI Analysis page for risk results.

**Chart 7: `pipeline_gantt(projects)`**
Horizontal bar Gantt chart with one bar per project. Bars colored by `risk_level`; x-axis uses UNIX millisecond timestamps to render as dates. A vertical `today` line (DANGER dashed) marks the current date. Chart height scales with project count (`len(projects) * 45 + 100`). Used on Projects page.

### Polling Pattern for Async AI Results

`poll_result()` implements a blocking polling loop using httpx (appropriate in Streamlit's synchronous execution model):

```python
def poll_result(result_id: int, max_wait: int = 120) -> dict:
    """Poll GET /api/ai/results/{result_id} every 2s until status != 'processing'."""
    deadline = time.time() + max_wait
    while time.time() < deadline:
        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.get(f"{API_BASE}/api/ai/results/{result_id}")
                resp.raise_for_status()
                data = resp.json().get("data", {})
                if data.get("status") != "processing":
                    return data
        except Exception:
            pass  # transient errors: keep polling
        time.sleep(2)
    return {"status": "timeout", "error": f"Analysis did not complete within {max_wait}s"}
```

The `5_AI_Analysis.py` page wraps the call in `st.spinner("Running AI analysis...")` to provide user feedback during the 2-120 second wait. Demo mode typically completes within 1-2 seconds (no LLM call). Live mode typically completes in 15-45 seconds depending on analysis complexity.

---

## 7. OMC Multi-Agent Development Pipeline

PharmaBudget AI was built end-to-end using **OMC v4.9.0** (oh-my-claudecode), an orchestration layer that coordinates multiple Claude Code agent instances for parallel software construction.

### How OMC Built This System

Rather than a single agent writing files sequentially, OMC decomposed the project into independent work streams and executed them in parallel across two build waves.

### Wave 1 — Parallel Build (3 Agents Simultaneously)

```
Wave 1 Start
    │
    ├── Agent 1: executor (backend)
    │   ├── backend/main.py         (FastAPI app, CORS, startup)
    │   ├── backend/database.py     (SQLAlchemy engine, SessionLocal)
    │   ├── backend/models.py       (6 ORM models)
    │   ├── backend/schemas.py      (Pydantic v2 + APIResponse[T])
    │   ├── backend/seed_data.py    (6 depts, 16 budgets, 5 projects, 15 txns)
    │   └── backend/routers/        (4 CRUD routers)
    │
    ├── Agent 2: executor (CrewAI)
    │   ├── backend/agents/agent_definitions.py  (5 agent factories)
    │   ├── backend/agents/crew.py               (DEMO_RESULTS + run_analysis_crew)
    │   └── backend/routers/ai_analysis.py       (202-async pattern)
    │
    └── Agent 3: executor (frontend)
        ├── frontend/app.py               (Streamlit entry, session state)
        ├── frontend/utils/api_client.py  (httpx wrapper, poll_result)
        ├── frontend/utils/charts.py      (7 Plotly factories)
        └── frontend/pages/               (6 numbered pages)
```

The three executors worked from a shared architectural specification produced by the **architect** agent in a pre-wave planning step. The architect defined:
- Database schema (all 6 tables with columns and constraints)
- API contract (all endpoints with request/response shapes)
- CrewAI agent roles and expected JSON output schemas
- Frontend page structure and session state contract

### Wave 2 — Quality and Documentation (2 Agents)

```
Wave 2 Start (after Wave 1 agents complete)
    │
    ├── Agent 4: verifier
    │   ├── Import tests: 7/7 backend modules
    │   ├── API smoke tests: all HTTP codes correct
    │   ├── Seed data verification: counts match spec
    │   ├── AI demo mode: all 5 analysis types return JSON
    │   └── Frontend syntax: 9/9 files pass ast.parse()
    │
    └── Agent 5: writer (this document)
        └── docs/TECHNICAL.md
```

### Agent Roles

| OMC Role | Count | Responsibilities |
|---|---|---|
| architect | 1 | System design, schema definition, API contract, inter-agent interface specification |
| executor | 3 (parallel) | Implementation of backend, CrewAI layer, and frontend simultaneously |
| verifier | 1 | Import testing, API smoke testing, seed data counts, syntax validation |
| writer | 1 | Technical documentation (this document) |

### Time Saved vs. Single-Agent Development

A sequential single-agent build of this system (backend → CrewAI → frontend → verification → documentation) would require serialized execution of all tasks. The OMC parallel approach compresses Wave 1's three workstreams into the duration of the longest single stream. For a system of this scope, estimated elapsed time reduction: **60-70%** compared to single-agent sequential execution.

The architect's upfront interface specification is the critical enabler: it allows the three executor agents to build independently without coordination overhead, relying on agreed contracts (API shapes, session state keys, chart function signatures) rather than reading each other's output.

---

## 8. Security Considerations

### API Key Management

`ANTHROPIC_API_KEY` is read exclusively via `os.getenv()`. It must be stored in a `.env` file (excluded from version control via `.gitignore`) or injected via environment at runtime. The `.env.example` file provides a template with a placeholder value. The key is never logged, serialized to the database, or returned in API responses.

### CORS Configuration

The current configuration in `backend/main.py` uses `allow_origins=["*"]`, which is appropriate for local development but **must be restricted before any production deployment**:

```python
# Current (dev): allow all origins
app.add_middleware(CORSMiddleware, allow_origins=["*"], ...)

# Required (production): restrict to known origins
app.add_middleware(CORSMiddleware, allow_origins=["https://your-domain.com"], ...)
```

### SQL Injection Prevention

All database interactions use SQLAlchemy ORM queries or parameterized `select()` statements. Raw SQL strings are not used in application code. The one exception is the health check (`SELECT 1`), which contains no user-supplied data.

### Authentication

The POC contains no authentication layer. Before production deployment, add:
- JWT-based authentication middleware on FastAPI (e.g., `python-jose` + `fastapi-security`)
- OAuth2 authorization code flow for browser-based access
- Per-endpoint role-based authorization decorators

### Atomic SQLite Writes

SQLite's WAL (Write-Ahead Logging) mode provides atomic writes. The `check_same_thread=False` engine argument is required because FastAPI serves requests from a thread pool; SQLAlchemy's `SessionLocal` scopes each request to its own connection, preventing cross-request state leakage. Background threads open separate `SessionLocal()` instances for the same reason.

### Input Validation

All API inputs are validated by Pydantic v2 before reaching route handlers. Invalid payloads return HTTP 422 with a structured error body. String length limits are enforced at the SQLAlchemy model level (e.g., `VARCHAR(100)` on name fields).

---

## 9. Deployment Guide

### Local Development

```bash
# Clone and enter the project
git clone <repository-url>
cd pharma-budget-ai

# Option A: one-command start (recommended)
./run.sh
# Creates .venv, installs deps, starts backend+frontend, seeds demo data, opens browser

# Option B: manual start
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env: set ANTHROPIC_API_KEY=sk-ant-... (optional; demo mode works without it)

# Terminal 1 — backend
DATABASE_URL="sqlite:///./data/pharma_budget.db" \
  uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 — seed data (once)
curl -X POST http://localhost:8000/api/seed

# Terminal 3 — frontend
PYTHONPATH="$(pwd)/frontend" \
  streamlit run frontend/app.py --server.port 8501
```

URLs:
- Dashboard: `http://localhost:8501`
- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Production Checklist

**Database**
- Replace SQLite with PostgreSQL by setting `DATABASE_URL=postgresql://user:pass@host:5432/pharmabudget`
- No code changes required; SQLAlchemy handles the dialect difference
- Run `init_db()` once on first deploy to create tables
- Add Alembic for schema migrations before any table changes

**Authentication**
- Add JWT middleware to all `/api/` routes
- Implement OAuth2 authorization code flow for the Streamlit frontend
- Store user identity in `triggered_by` field on `AIAnalysisResult`

**CORS**
- Change `allow_origins=["*"]` to `allow_origins=["https://your-domain.com"]`

**API Key**
- Store `ANTHROPIC_API_KEY` in a secrets manager (AWS Secrets Manager, HashiCorp Vault, GCP Secret Manager)
- Inject into the container/process environment at runtime
- Never commit to version control

**Process Manager**
```bash
# gunicorn with uvicorn workers
gunicorn backend.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --workers 4 \
  --bind 0.0.0.0:8000

# nginx reverse proxy (terminating TLS, serving Streamlit on 443)
```

**Rate Limiting**
- Add `slowapi` rate limiting on `/api/ai/analyze/{type}` — AI analysis runs are expensive
- Recommended: 10 requests per user per minute on AI endpoints

**Logging and Monitoring**
- Configure structured JSON logging (replace `logging.getLogger()` with `structlog`)
- Expose `/metrics` with Prometheus counters for analysis request rates and durations
- Alert on `status="error"` records in `ai_analysis_results`

---

## 10. Testing

### Module Import Tests (7/7 pass)

All backend modules must be importable without runtime errors:

```
backend.main              ✓
backend.database          ✓
backend.models            ✓
backend.schemas           ✓
backend.seed_data         ✓
backend.agents.agent_definitions  ✓
backend.agents.crew       ✓
```

### API Smoke Tests

| Endpoint | Expected HTTP Code | Verification |
|---|---|---|
| `GET /health` | 200 | `{"status": "ok", "db": "connected"}` |
| `POST /api/seed` | 200 | `{"status": "success"}` |
| `GET /api/departments/` | 200 | Non-empty list |
| `GET /api/budgets/summary` | 200 | `total_allocated > 0` |
| `GET /api/budgets/variance` | 200 | Non-empty list |
| `GET /api/projects/` | 200 | Non-empty list |
| `GET /api/transactions/` | 200 | Non-empty list |
| `POST /api/ai/analyze/variance` | 202 | `result_id` in response |
| `GET /api/ai/results/{id}` | 200 | `status` field present |
| `GET /api/ai/alerts` | 200 | List (may be empty) |

### Seed Data Verification

After `POST /api/seed`, the database must contain:

| Table | Expected Count |
|---|---|
| departments | 6 |
| budgets | 16 |
| projects | 5 |
| transactions | 15 |
| budget_alerts | 3 |

### AI Demo Mode Verification

With `ANTHROPIC_API_KEY` unset, each analysis type must return a `complete` result within 5 seconds:

```
POST /api/ai/analyze/variance     → poll → status="complete", result_json contains "flags"
POST /api/ai/analyze/forecast     → poll → status="complete", result_json contains "monthly_breakdown"
POST /api/ai/analyze/compliance   → poll → status="complete", result_json contains "overall_score"
POST /api/ai/analyze/optimization → poll → status="complete", result_json contains "opportunities"
POST /api/ai/analyze/risk         → poll → status="complete", result_json contains "program_risk_register"
```

### Frontend Syntax Validation

All frontend Python files pass `ast.parse()` without errors (9/9 files):

```
frontend/app.py                   ✓
frontend/utils/api_client.py      ✓
frontend/utils/charts.py          ✓
frontend/pages/1_Dashboard.py     ✓
frontend/pages/2_Budgets.py       ✓
frontend/pages/3_Transactions.py  ✓
frontend/pages/4_Projects.py      ✓
frontend/pages/5_AI_Analysis.py   ✓
frontend/pages/6_Reports.py       ✓
```

---

## 11. Configuration Reference

All configuration is supplied via environment variables. The system reads these at startup; no configuration files beyond `.env` are used.

| Variable | Default | Required | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | `""` (empty) | No | Anthropic API key for live CrewAI analysis. If absent or empty, the system operates in demo mode using `DEMO_RESULTS`. Format: `sk-ant-api03-...` |
| `DATABASE_URL` | `sqlite:///./data/pharma_budget.db` | No | SQLAlchemy database URL. Supports any SQLAlchemy-compatible dialect. For PostgreSQL: `postgresql://user:password@host:5432/dbname` |
| `API_BASE_URL` | `http://localhost:8000` | No | Base URL that the Streamlit frontend uses to reach the FastAPI backend. Override in containerized deployments where services communicate over an internal network. |

### `.env` File Format

```bash
# .env — never commit to version control
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
DATABASE_URL=sqlite:///./data/pharma_budget.db
API_BASE_URL=http://localhost:8000
```

The `run.sh` script exports variables from `.env` using:

```bash
export $(grep -v '^#' .env | xargs) 2>/dev/null || true
```

### Default Ports

| Service | Default Port | Override |
|---|---|---|
| FastAPI backend | 8000 | `uvicorn --port <n>` |
| Streamlit frontend | 8501 | `streamlit run --server.port <n>` |

### Fiscal Year ID Mapping

The frontend maps calendar years to database fiscal year IDs using a hardcoded dict in `app.py`. The seed data creates fiscal years with these IDs:

| Calendar Year | `fiscal_year_id` |
|---|---|
| 2024 | 1 |
| 2025 | 2 |
| 2026 | 3 |

---

*PharmaBudget AI v1.0 — Built with OMC v4.9.0 (oh-my-claudecode) + CrewAI 0.80.0 + claude-sonnet-4-5-20251001*
