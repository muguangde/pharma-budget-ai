# PharmaBudget AI — Product Document

**Version:** 1.0
**Date:** March 21, 2026
**Status:** POC — Validated and Tested
**Classification:** Internal / Product Team

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Solution Overview](#3-solution-overview)
4. [Key Features](#4-key-features)
5. [User Personas & Use Cases](#5-user-personas--use-cases)
6. [Demo Scenario](#6-demo-scenario)
7. [Roadmap](#7-roadmap)
8. [Success Metrics](#8-success-metrics)

---

## 1. Executive Summary

PharmaBudget AI is an AI-powered budget intelligence platform purpose-built for large pharmaceutical companies managing complex, multi-departmental R&D portfolios. It replaces fragmented spreadsheet workflows with a unified, real-time decision layer that automatically detects variances, forecasts clinical trial costs, monitors regulatory compliance, and surfaces optimization opportunities — all driven by a coordinated crew of five specialized AI agents.

**The system currently manages a $263M pharmaceutical portfolio** spanning six departments and five active clinical pipeline projects, delivering insights in seconds that previously required days of analyst effort.

### Key Metrics at a Glance

| Metric | Value |
|---|---|
| Total portfolio under management | $263M |
| Departments tracked | 6 (Oncology R&D, Clinical Operations, Regulatory Affairs, Commercial, Manufacturing, Medical Affairs) |
| Active clinical pipeline projects | 5 (Phase I through NDA) |
| AI agents orchestrated | 5 specialized CrewAI agents |
| Demo analysis turnaround | ~15 seconds |
| Savings opportunities identified | $18.5M across 3 categories |
| Compliance score baseline | 78/100 |
| Portfolio risk score | 65/100 |

### Core Value Proposition

> PharmaBudget AI transforms pharmaceutical budget management from a reactive, monthly reporting exercise into a proactive, real-time intelligence system — giving finance, clinical ops, and regulatory teams the foresight to prevent overruns before they become audit findings.

**Who it is for:** CFOs, VP Finance, Clinical Operations Heads, Regulatory Affairs Directors, and Financial Analysts at mid-to-large pharmaceutical companies ($500M+ annual R&D spend).

---

## 2. Problem Statement

### 2.1 Current State: The Spreadsheet Problem

Pharmaceutical budget management today is almost universally Excel-driven. A typical large pharma finance team maintains dozens of interlinked workbooks per department, manually updated monthly, reconciled quarterly, and consolidated by hand before board reporting. This produces a system that is simultaneously data-rich and insight-poor.

**The core dysfunction:**

- Variance detection lags by 30–45 days from when an overspend actually occurs
- Clinical trial cost overruns are identified only at month-end invoice reconciliation
- Compliance exposure accumulates invisibly between formal audits
- No single source of truth exists across departments

### 2.2 Pharma-Specific Pain Points

Pharmaceutical budget management carries risks that are structurally different from other industries:

| Pain Point | Description | Consequence |
|---|---|---|
| Clinical trial cost overruns | CRO invoices arrive weeks after services are rendered; enrollment velocity is unpredictable | Phase III projects routinely consume 15–25% more than plan |
| FDA user fee deadlines | PDUFA fees are fixed, non-negotiable, and date-sensitive | Missed payments trigger application holds; late detection means budget reallocation crises |
| Sunshine Act compliance | Physician payment tracking requires real-time aggregation; manual processes miss thresholds | DOJ enforcement actions, reputational risk, fines up to $150K per violation |
| CRO contract management | Multi-year, milestone-based contracts with change order complexity | Commitment vs. actual gaps of $5M–$20M go undetected for quarters |
| Multi-entity consolidation | Global trials span CROs, sites, and currencies across 20+ countries | FX exposure and intercompany eliminations distort budget picture |

### 2.3 Industry Data: The Cost of Inaction

The consequences of inadequate pharmaceutical budget intelligence are well-documented:

- **40% of pharmaceutical projects exceed their original budget** by more than 10% (industry benchmark)
- The average Phase III oncology trial runs **$300M–$600M**; a 15% overrun represents $45M–$90M of unplanned spend
- Manual compliance processes generate **3–5 audit findings per year** on average for pharma finance teams
- Financial analysts spend **8+ hours per week** on variance reconciliation that produces backward-looking, not predictive, insight
- Budget reforecasts are conducted quarterly at best — making course-correction reactive, not preventive

### 2.4 The Gap

The market has point solutions: ERP systems (SAP, Oracle) for transaction capture, and BI tools (Tableau, Power BI) for visualization. Neither provides the **AI intelligence layer** that interprets the numbers, identifies risks, and recommends actions. PharmaBudget AI fills that gap.

---

## 3. Solution Overview

### 3.1 AI-First Budget Intelligence

PharmaBudget AI is not a dashboard layered on top of existing data. It is an AI-first system where five specialized agents continuously analyze budget data across variance, forecasting, compliance, optimization, and risk dimensions — then surface findings in natural language that finance and clinical teams can act on immediately.

The platform operates in two modes:

- **Demo Mode:** Fully functional with pre-loaded $263M portfolio data; no API key required. Suitable for evaluation, training, and stakeholder demonstrations.
- **Live Mode:** Connected to `claude-sonnet-4-5-20251001` via Anthropic API; agents perform real analysis against live data.

### 3.2 Three-Layer Architecture

```
╔══════════════════════════════════════════════════════════════════╗
║                    USER INTERFACE LAYER                          ║
║                                                                  ║
║   ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐    ║
║   │  Executive  │  │   Budget     │  │   AI Intelligence  │    ║
║   │  Dashboard  │  │  Management  │  │      Center        │    ║
║   └─────────────┘  └──────────────┘  └────────────────────┘    ║
║   ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐    ║
║   │  Clinical   │  │ Transaction  │  │   Financial        │    ║
║   │  Pipeline   │  │   Ledger     │  │   Reports          │    ║
║   └─────────────┘  └──────────────┘  └────────────────────┘    ║
║                  [Streamlit Frontend]                            ║
╠══════════════════════════════════════════════════════════════════╣
║                   AI INTELLIGENCE LAYER                          ║
║                                                                  ║
║   ┌──────────────────────────────────────────────────────────┐  ║
║   │                  CrewAI Orchestrator                     │  ║
║   │                                                          │  ║
║   │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │  ║
║   │  │  Variance   │  │  Clinical   │  │   Compliance    │ │  ║
║   │  │  Analyst    │  │ Forecaster  │  │    Monitor      │ │  ║
║   │  └─────────────┘  └─────────────┘  └─────────────────┘ │  ║
║   │  ┌─────────────┐  ┌─────────────┐                       │  ║
║   │  │Optimization │  │    Risk     │                       │  ║
║   │  │ Strategist  │  │  Assessor   │                       │  ║
║   │  └─────────────┘  └─────────────┘                       │  ║
║   │                                                          │  ║
║   │         [claude-sonnet-4-5-20251001 / Demo LLM]          │  ║
║   └──────────────────────────────────────────────────────────┘  ║
║                  [FastAPI Backend]                               ║
╠══════════════════════════════════════════════════════════════════╣
║                      DATA LAYER                                  ║
║                                                                  ║
║   ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐     ║
║   │  Budget &    │  │  Clinical    │  │   Transaction    │     ║
║   │  Department  │  │  Pipeline    │  │     Ledger       │     ║
║   │    Tables    │  │    Tables    │  │     Tables       │     ║
║   └──────────────┘  └──────────────┘  └──────────────────┘     ║
║                   [SQLite Database]                              ║
╚══════════════════════════════════════════════════════════════════╝
```

### 3.3 Technology Stack

| Component | Technology | Role |
|---|---|---|
| Backend API | FastAPI (Python) | REST endpoints, data access, agent orchestration |
| Database | SQLite | Structured budget, transaction, and project data |
| AI Orchestration | CrewAI | Multi-agent task routing and execution |
| LLM | claude-sonnet-4-5-20251001 | Natural language reasoning for all 5 agents |
| Frontend | Streamlit | Interactive dashboards, charts, and reports |
| Build Pipeline | OMC (oh-my-claudecode) | Multi-agent development and testing pipeline |

### 3.4 OMC + CrewAI Orchestration Model

PharmaBudget AI was built using the **OMC (oh-my-claudecode) multi-agent pipeline**, which coordinated parallel development across backend, frontend, data modeling, and agent design. This same architectural pattern is reflected in the runtime: CrewAI orchestrates the five budget agents so that a single analysis request fans out across all relevant specialists and returns a synthesized, cross-dimensional finding — not five isolated reports.

The orchestration model means that a single "Run Full Analysis" trigger:

1. Dispatches tasks to all 5 agents simultaneously
2. Each agent receives contextual budget data scoped to its domain
3. Findings are synthesized into a unified briefing with prioritized action items
4. Results are persisted and surfaced in the AI Intelligence Center UI

---

## 4. Key Features

### 4.1 Executive Dashboard

The Executive Dashboard is the primary landing page, designed for C-suite and VP-level users who need an immediate read on portfolio health without navigating sub-screens.

**Real-Time KPI Cards**

| KPI | Current Value | Description |
|---|---|---|
| Total Budget | $263.0M | Full-year approved portfolio budget |
| YTD Spend | $157.5M | Actual expenditure year-to-date |
| Utilization | 59.9% | YTD Spend / Total Budget |
| Active Projects | 5 | Clinical pipeline projects currently tracking |

**Visual Analytics Panels**

- **Department Utilization Bar Chart:** Side-by-side budget vs. actual for all 6 departments, color-coded to flag over-threshold utilization (>70% of budget with >50% of year remaining)
- **Budget vs. Actual Trend:** Monthly cumulative actual vs. plan line chart, showing trajectory against full-year target
- **Monthly Spend Heatmap:** Calendar-view spend intensity by department and month, revealing seasonal patterns (e.g., Q4 regulatory filing spikes)
- **Department Breakdown Pie Chart:** Portfolio composition by department spend, useful for board-level budget allocation conversations

**Active Alerts Panel**

The dashboard surfaces the top-priority alerts from across all agents. Alerts are classified by severity:

| Severity | Color | Example Trigger |
|---|---|---|
| High | Red | Department overspend >15% above plan |
| Medium | Orange | Enrollment delay risk detected in Phase III trial |
| Low | Yellow | Vendor invoice aging >45 days |
| Info | Blue | Q3 budget reforecast window opening |

Example live alerts at demo state:
- **[HIGH]** ONC-RD Equipment: 19.4% over plan ($2.3M variance)
- **[HIGH]** REG-AFF Consulting: 40.0% over plan ($480K variance)

---

### 4.2 Budget Management

The Budget Management module provides full line-item visibility and control across all six departments and their associated cost categories.

**Department Coverage**

| Department | FY Budget | YTD Actual | Utilization |
|---|---|---|---|
| Oncology R&D | $85.0M | $52.3M | 61.5% |
| Clinical Operations | $72.0M | $41.8M | 58.1% |
| Regulatory Affairs | $18.5M | $12.4M | 67.0% |
| Commercial | $35.0M | $19.2M | 54.9% |
| Manufacturing | $28.5M | $17.6M | 61.8% |
| Medical Affairs | $24.0M | $14.2M | 59.2% |

**Cost Categories Tracked Per Department**

- Personnel (salaries, benefits, contractors)
- Equipment (capital and operating leases)
- Consulting / Professional Services
- Clinical Studies / CRO Fees
- Regulatory Fees (PDUFA, BLA, IND)
- Travel & Conferences
- IT & Software Licenses
- Other / Miscellaneous

**Variance Heatmap**

The variance heatmap is the single most-used feature by financial analysts. It renders a color-coded grid of department × cost category combinations:

- **Red cells:** Actual spend exceeds budget by >10%
- **Orange cells:** Actual spend exceeds budget by 5–10%
- **Green cells:** Spend within plan or under budget
- **Grey cells:** No spend recorded (uncommitted budget)

Clicking any cell drills into the underlying transactions, showing vendor, date, amount, and approval status.

**Budget Workflows**

- **Budget Creation:** Structured entry form with department, category, and quarterly phasing
- **Budget Amendment:** Change request workflow with before/after comparison and approval routing
- **Commitment Tracking:** Purchase orders and signed contracts recorded as commitments separate from actuals, providing true Available-to-Commit (ATC) balance

---

### 4.3 AI Intelligence Center — 5 CrewAI Agents

The AI Intelligence Center is the analytical core of the platform. Each of the five CrewAI agents specializes in a distinct dimension of pharmaceutical budget intelligence. Agents can be triggered individually for targeted analysis or collectively for a full portfolio review.

---

#### Agent 1: Budget Variance Analyst

**Purpose:** Detect and explain material budget variances across all departments and cost categories. Distinguish between timing differences, true overruns, and scope changes.

**What It Analyzes:**
- Actual vs. budget by department, category, and time period
- Variance magnitude, direction, and trend (improving or deteriorating)
- Root cause classification (volume vs. price vs. scope vs. timing)
- Prior-period comparison to identify accelerating vs. decelerating variances

**Sample Output:**

```
BUDGET VARIANCE ANALYSIS — FY2026 YTD (as of March 2026)

CRITICAL VARIANCES (>10% unfavorable):

1. ONC-RD | Equipment
   Budget: $11.9M  |  Actual: $14.2M  |  Variance: +$2.3M (+19.4%)
   Assessment: Accelerated capital equipment procurement for the Phase II
   expansion lab in Q1. PO was approved in December but invoices landed in
   January–February, creating a front-loading effect. Not a true overrun;
   recommend re-phasing $1.8M to Q2 budget to reflect actual timing.

2. REG-AFF | Consulting
   Budget: $1.2M  |  Actual: $1.68M  |  Variance: +$480K (+40.0%)
   Assessment: Unplanned engagement with external regulatory strategist for
   the OMC-3001 NDA submission package, originally scoped for H2. Engagement
   began in January following FDA feedback on the pre-NDA meeting. This is a
   true scope increase requiring a budget amendment of $350K.

FAVORABLE VARIANCES (>10% favorable, potential for reallocation):

3. COMM | Travel & Conferences
   Budget: $2.8M  |  Actual: $1.6M  |  Variance: -$1.2M (-42.9%)
   Assessment: Q1 conference calendar shift. ASCO postponed to June from April.
   Budget will be consumed in Q2; no reallocation recommended at this stage.

OVERALL VARIANCE SUMMARY:
  Total Budget (YTD): $157.5M  |  Total Actual: $157.5M  |  Net: On Plan
  Departments with >5% unfavorable variance: 2 of 6
  Departments with favorable variance: 3 of 6
```

---

#### Agent 2: Clinical Trial Forecaster

**Purpose:** Project forward-looking cost trajectories for all active clinical pipeline projects, incorporating enrollment velocity, site activation rates, and CRO milestone schedules.

**What It Analyzes:**
- Per-project budget vs. actual vs. remaining forecast
- Enrollment rate vs. plan (patients enrolled per site per month)
- CRO milestone completion and associated billing triggers
- Phase transition timelines and budget impact of delays

**Clinical Pipeline Projects Tracked:**

| Project | Phase | Indication | Budget | YTD Actual |
|---|---|---|---|---|
| OMC-1001 | Phase I | Solid Tumors | $8.5M | $4.2M |
| OMC-2001 | Phase III | Non-Small Cell Lung Cancer | $120.0M | $68.4M |
| OMC-3001 | NDA Filing | Breast Cancer | $25.0M | $18.7M |
| OMC-4001 | Phase II | Colorectal Cancer | $42.0M | $19.8M |
| OMC-5001 | Phase I | Rare Disease | $12.0M | $4.1M |

**Sample Output:**

```
CLINICAL TRIAL COST FORECAST — Q2/Q3 2026 OUTLOOK

HIGH PRIORITY — OMC-2001 (Phase III, NSCLC):
  Current enrollment: 847 of 1,200 patients (70.6%)
  Enrollment velocity: 38 patients/month (vs. 52/month planned)
  Site activation: 34 of 40 sites active (85%)

  FORECAST ALERT: At current enrollment velocity, database lock will slip
  from September 2026 to January 2027. This triggers:
    - 4-month CRO extension: +$218K/month = +$872K
    - Site maintenance costs (34 sites × 4 months): +$680K
    - Covance data management extension: +$156K
    - Statistical analysis delay (Medidata): +$89K

  PROJECTED OVERSPEND (Q3 2026 recognition): +$318K above Q3 plan
  FULL-YEAR IMPACT: +$1.8M vs. FY2026 budget if no remediation

  RECOMMENDED ACTION: Activate 4 additional sites in Southeast Asia
  (pre-qualified, startup costs ~$120K); accelerate screen failure rate
  review to optimize eligibility criteria.

WATCH — OMC-4001 (Phase II, Colorectal):
  Enrollment on plan. Q3 interim analysis cost ($340K) not yet in forecast.
  Recommend adding to Q3 budget view.
```

---

#### Agent 3: Regulatory Compliance Monitor

**Purpose:** Track and flag financial compliance risks including Sunshine Act physician payment thresholds, FDA user fee payment deadlines, and internal controls compliance.

**What It Analyzes:**
- Aggregate physician and teaching hospital payments (Sunshine Act reporting thresholds)
- FDA PDUFA, BLA, and IND fee payment schedules vs. cash positions
- SOX-relevant control attestations and open items
- Travel and entertainment policy compliance by department
- Anti-kickback statute exposure in medical affairs spend

**Sample Output:**

```
REGULATORY COMPLIANCE MONITOR — MARCH 2026 REPORT

COMPLIANCE SCORE: 78 / 100  (Previous month: 81 / 100)
Score decline driven by: 2 new Sunshine Act threshold breaches detected

SUNSHINE ACT EXPOSURE:
  Total physician payments YTD: $340,000
  Payments requiring CMS Open Payments reporting: $340,000
  Payments within 30 days of threshold breach ($10,000/physician):
    - Dr. Raymond Vasquez (KOL, NSCLC): $9,200 YTD — $800 to threshold
    - Dr. Priya Anand (Breast Cancer PI): $8,750 YTD — $1,250 to threshold
  ACTION REQUIRED: Alert Medical Affairs before scheduling next advisory
  board. Two KOLs are approaching the enhanced disclosure threshold.

FDA USER FEE CALENDAR:
  PDUFA Fee (OMC-3001 NDA): $4,048,834 due October 1, 2026
  Budget reserved: $4,048,834 ✓ Confirmed in Regulatory Affairs budget
  Payment window: Must be received by FDA by October 1
  Recommendation: Initiate wire transfer no later than September 25, 2026

SOX COMPLIANCE:
  Open control deficiencies: 1 (Medium — manual journal entry approval SLA)
  Management response due: April 15, 2026
  No material weaknesses identified

INTERNAL POLICY:
  T&E policy exceptions YTD: 14 transactions ($28,400)
  Largest exception: $4,200 — Commercial team, ASCO planning dinner
  Exception rate: 2.1% of T&E transactions (within 3% policy threshold)
```

---

#### Agent 4: Budget Optimization Strategist

**Purpose:** Identify concrete cost reduction and reallocation opportunities across the portfolio, benchmarking against industry spend norms and internal patterns.

**What It Analyzes:**
- Vendor spend concentration and renegotiation leverage
- Underutilized budget lines available for strategic reallocation
- Duplicate or overlapping service contracts across departments
- Benchmark comparison vs. pharma industry cost norms by category
- Clinical trial operational efficiency (cost per patient enrolled)

**Sample Output:**

```
BUDGET OPTIMIZATION ANALYSIS — FY2026

TOTAL SAVINGS IDENTIFIED: $18.5M across 3 opportunity categories

OPPORTUNITY 1 — CRO Contract Renegotiation: $12.0M potential
  Covance (OMC-2001, OMC-4001): Current rate $2,850/patient
  Industry benchmark for comparable Phase II/III oncology: $2,200–$2,500/pt
  Basis for renegotiation: Combined patient volume across 2 studies = 1,680 pts
  Estimated savings at $2,600/patient blended rate: $420K (OMC-2001) + $336K
  (OMC-4001) = $756K direct; plus data management and central lab rebid = $12.0M
  CONFIDENCE: High — Covance relationship renewal due Q3 2026

OPPORTUNITY 2 — Duplicate IT/Software Licenses: $1.5M potential
  Medidata Rave licenses: 340 active user seats across Clinical Ops and R&D
  Utilization audit shows 87 seats unused in past 90 days
  Seat reduction to 253 active + 20% buffer = 304 seats
  Estimated annual savings: $1.5M at current per-seat pricing
  RISK: Low — seat reduction requires 30-day notice to Medidata

OPPORTUNITY 3 — Manufacturing Capacity Reallocation: $5.0M potential
  OMC-3001 NDA submission shifts drug substance manufacturing to external CMO
  Internal Lonza slot (400L bioreactor) now uncommitted for Q3–Q4 2026
  Option: Sublease slot to partner company for process development work
  Revenue opportunity: $5.0M at market rate for 2 × 8-week campaigns
  RISK: Medium — requires legal review of facility agreement sublease terms

REALLOCATION RECOMMENDATION:
  Redirect $2.1M from Commercial Travel (favorable variance) to OMC-2001
  site activation costs ($1.4M) and OMC-4001 Q3 interim analysis ($340K)
  Remaining $360K held as contingency reserve.
```

---

#### Agent 5: R&D Risk Assessor

**Purpose:** Assess portfolio-level and project-level financial risk, incorporating probability-weighted scenarios for trial outcomes, regulatory timelines, and external market factors.

**What It Analyzes:**
- Per-project risk scoring across enrollment, safety, regulatory, and financial dimensions
- Portfolio concentration risk (therapeutic area, phase, mechanism)
- Probability-adjusted NPV impact of key risk scenarios
- External risk factors: competitive landscape, FDA review timelines, CRO capacity
- Correlation between projects (shared investigators, sites, or CROs)

**Sample Output:**

```
R&D RISK ASSESSMENT — PORTFOLIO SCORECARD (March 2026)

PORTFOLIO RISK SCORE: 65 / 100
(100 = highest risk; 0 = no risk)
Risk trend: +3 points vs. prior month (deteriorating)
Primary drivers: OMC-2001 enrollment delay, OMC-3001 NDA timeline

PROJECT-LEVEL RISK RATINGS:

┌───────────┬─────────────┬──────────────┬──────────────┬─────────────────────────────────────┐
│ Project   │ Phase       │ Risk Rating  │ Risk Score   │ Primary Risk Driver                 │
├───────────┼─────────────┼──────────────┼──────────────┼─────────────────────────────────────┤
│ OMC-1001  │ Phase I     │ HIGH         │ 72 / 100     │ Enrollment delays at 3 of 5 sites   │
│ OMC-2001  │ Phase III   │ HIGH         │ 71 / 100     │ Enrollment velocity 27% below plan  │
│ OMC-3001  │ NDA Filing  │ MEDIUM       │ 55 / 100     │ CMC section resubmission likely     │
│ OMC-4001  │ Phase II    │ MEDIUM       │ 48 / 100     │ Interim analysis GO/NO-GO in Q3     │
│ OMC-5001  │ Phase I     │ LOW          │ 28 / 100     │ On track; small patient population  │
└───────────┴─────────────┴──────────────┴──────────────┴─────────────────────────────────────┘

HIGH-RISK DETAIL — OMC-1001 (Phase I, Solid Tumors):
  Financial risk: $2.1M at risk if protocol amendment required (DLT review)
  Probability of amendment: 35% based on current DLT rate in Cohort 3
  Probability-weighted financial exposure: $735K
  Mitigation: Reserve $750K contingency; escalation meeting with medical
  monitor scheduled for April 8, 2026

SCENARIO ANALYSIS — OMC-2001 (Phase III):
  Base case (enrollment recovers to 45 pts/month): Budget impact = +$1.8M
  Bear case (enrollment stays at 38 pts/month): Budget impact = +$4.2M
  Bull case (4 new sites activated, 55 pts/month): Budget impact = -$200K
  Recommended action: Initiate site activation NOW to preserve bull case option

PORTFOLIO CONCENTRATION NOTE:
  58% of clinical budget is concentrated in OMC-2001 alone ($120M of $207.5M
  clinical budget). A Phase III failure would require immediate reallocation
  planning across all six departments. Board should be briefed on contingency
  budget scenarios for this event.
```

---

### 4.4 Clinical Pipeline Tracking

The Clinical Pipeline module provides a project-portfolio view across all five active studies, combining financial tracking with operational milestone visibility.

**Pipeline Visualization (Phase Progression)**

```
Phase I ──────────── Phase II ──────────── Phase III ──────── NDA ──── Approval

OMC-1001  [==========>                                                          ]
OMC-5001  [=========>                                                           ]
OMC-4001  [=============================>                                       ]
OMC-2001  [============================================================>        ]
OMC-3001  [================================================================>    ]
```

**Per-Project Tracking Panel**

Each project card displays:

| Field | Description |
|---|---|
| Project ID & Name | e.g., OMC-2001: SYNAPSE-301 (NSCLC Phase III) |
| Indication & Phase | Non-Small Cell Lung Cancer / Phase III |
| Total Budget | $120.0M |
| YTD Spend | $68.4M (57.0%) |
| Remaining Budget | $51.6M |
| Enrollment Status | 847 / 1,200 patients (70.6%) |
| Next Milestone | Enrollment completion — target Sep 2026 |
| Risk Badge | HIGH / MEDIUM / LOW |
| Lead CRO | Covance |

**Risk Level Badges**

Risk badges are dynamically assigned by the R&D Risk Assessor agent and updated with each analysis run. They reflect a composite of financial, operational, and regulatory risk factors specific to each study's current state.

---

### 4.5 Transaction Ledger

The Transaction Ledger provides a complete, auditable record of all financial activity across the portfolio — essential for SOX compliance, CRO invoice reconciliation, and internal audit.

**Transaction Types**

| Type | Description | Example |
|---|---|---|
| Actual | Posted invoices and payroll charges | Covance invoice #CV-2026-0312 — $845,000 |
| Commitment | Signed contracts and approved POs | Lonza manufacturing PO — $3,200,000 |
| Forecast | Planned future spend based on current run rate | Q3 Medidata fees — $156,000 |

**Vendor Ecosystem Tracked**

The system tracks spend across the full pharmaceutical vendor landscape:

- **CROs:** Covance, ICON, PRA Health Sciences, Syneos Health
- **CMOs:** Lonza, Catalent, Samsung Biologics
- **Technology:** Medidata, Veeva, Oracle Health Sciences
- **Regulatory:** Parexel Consulting, Covington & Burling
- **Labs:** Covance Central Lab, Pacific Biotech

**Ledger Features**

- Full-text search across vendor name, description, project code, and department
- Date-range filtering and department/project faceting
- Running total chart showing cumulative spend trajectory vs. approved budget
- Export to CSV for ERP reconciliation or audit package preparation
- Approval status column (Pending / Approved / Disputed) with escalation workflow

---

### 4.6 Financial Reports

The Financial Reports module generates board-ready and audit-ready outputs directly from the live data, eliminating the manual extraction and formatting step that currently consumes analyst time.

**Report Types**

**Budget vs. Actual by Department**

Tabular P&L-style report showing budget, actual, variance ($), and variance (%) for each department and cost category. Formatted for direct inclusion in board packages or quarterly business reviews.

**Quarterly Breakdown (Q1–Q4)**

Quarterly view of budget phasing vs. actual spend, enabling reforecast accuracy assessment and Q4 landing zone projection. Includes prior-year comparison column for year-over-year trend analysis.

**Compliance Status Cards**

Visual summary cards for each active compliance domain:

| Domain | Status | Score | Key Finding |
|---|---|---|---|
| Sunshine Act | Warning | 78/100 | $340K flagged; 2 KOLs near threshold |
| SOX Controls | On Track | 92/100 | 1 open item, medium severity |
| FDA Fee Schedule | On Track | 100/100 | $4.05M reserved for OMC-3001 NDA |
| T&E Policy | On Track | 96/100 | 14 exceptions, within policy threshold |

**Export Capabilities**

- CSV export for all tabular data
- Designed for downstream use in Excel, PowerPoint board decks, or ERP upload
- Consistent column headers and formatting for repeatable monthly reporting cycles

---

## 5. User Personas & Use Cases

### 5.1 CFO / VP Finance

**Profile:** Responsible for full P&L oversight, board reporting, and capital allocation decisions. Interacts with budget data monthly for board preparation; needs confidence in numbers without re-deriving them from source.

**Primary Use Cases:**
1. Monthly board reporting: pull executive summary, variance narrative, and compliance status in one session
2. Reforecast sign-off: review AI-generated variance explanations and optimization opportunities before presenting to CEO
3. Clinical portfolio risk briefing: understand probability-weighted financial exposure across pipeline

**Workflow Before PharmaBudget AI:**
- Receive Excel files from 6 department heads (2–3 days before needed)
- Reconcile intercompany differences manually (4–6 hours)
- Draft variance narrative from raw numbers (2 hours)
- Total: ~2 full working days per reporting cycle

**Workflow With PharmaBudget AI:**
- Open Executive Dashboard: see consolidated KPIs in real time
- Run full AI analysis: receive synthesized variance narrative, risk flags, and optimization opportunities in ~15 seconds
- Export compliance status cards directly into board deck template
- Total: 15–30 minutes per reporting cycle

**Time Savings:** ~2 hours of manual analysis reduced to 15 seconds of AI analysis, per reporting cycle.

---

### 5.2 Clinical Operations Head

**Profile:** Manages day-to-day execution of clinical trials, including site relationships, CRO oversight, enrollment performance, and protocol deviation management. Budget accountability for the Clinical Operations department ($72M).

**Primary Use Cases:**
1. Monthly CRO invoice review and approval
2. Enrollment velocity monitoring vs. plan; proactive alert to Finance when timelines slip
3. CRO contract change order assessment (should we approve this CO? What's the budget impact?)

**Pain Points Addressed:**

The Clinical Operations Head is typically the first to know about enrollment problems but the last to communicate their budget impact — often because translating operational data into financial consequences requires Finance involvement. PharmaBudget AI eliminates this translation step.

**Value Delivered:**
- Clinical Trial Forecaster agent automatically converts enrollment shortfall (e.g., -27% vs. plan) into a dollar impact ($318K Q3 overspend, $1.8M full-year)
- Proactive overspend alerts surface before month-end, enabling discussion with Finance before the number is locked
- CRO spend tracked against committed contract value, flagging change order exposure before invoices arrive

---

### 5.3 Regulatory Affairs Director

**Profile:** Leads regulatory strategy for all pipeline programs; budget owner for the Regulatory Affairs department ($18.5M). Primary compliance exposure is FDA user fee management and Sunshine Act oversight of medical affairs payments to healthcare professionals.

**Primary Use Cases:**
1. FDA user fee payment scheduling (PDUFA fees are strict deadlines with no grace period)
2. Sunshine Act payment aggregation and pre-reporting threshold monitoring
3. External regulatory consulting spend (high-value, high-visibility contracts)

**Value Delivered:**
- Compliance Monitor agent surfaces Sunshine Act threshold proximity in real time — preventing accidental breach rather than reporting it after the fact
- FDA fee calendar integrated into the compliance dashboard with a countdown-to-deadline view and recommended wire transfer initiation date
- REG-AFF Consulting variance (40% over plan) automatically flagged and root-caused, enabling budget amendment before audit

**Key Metric:** Zero compliance surprises. The $340K Sunshine Act exposure identified automatically by the Compliance Monitor would previously have been caught only at year-end Open Payments preparation — after the breach had already occurred.

---

### 5.4 Financial Analyst

**Profile:** Day-to-day budget operations: entering transactions, reconciling CRO invoices, running variance reports, and supporting the monthly close process. Primary power user of the Transaction Ledger and Budget Management modules.

**Primary Use Cases:**
1. Daily budget monitoring: check for unexpected transactions or approval-pending items
2. Monthly variance report preparation for department heads
3. Transaction entry and commitment tracking for new POs and contracts

**Value Delivered:**
- Variance heatmap provides instant visual identification of problem areas, replacing the manual process of scanning 6 department Excel files and highlighting cells
- Transaction ledger search and filter eliminates the need to query ERP systems directly for audit support
- AI-generated variance narratives reduce report-writing time from 2 hours to review-and-approve

**Weekly Time Savings:** 8 hours per analyst per week (variance reconciliation and report preparation), representing approximately 400 hours/year per FTE.

---

## 6. Demo Scenario

The following walkthrough demonstrates the full PharmaBudget AI capability in approximately 5 minutes. No API key is required; the system runs in Demo Mode with the pre-loaded $263M portfolio.

**Prerequisites:** Application running locally (`streamlit run frontend/app.py`) or via the provided `run.sh` script.

---

### Step 1 — Executive Dashboard (60 seconds)

Open the application. The Executive Dashboard loads automatically.

**Observe:**
- Total Budget: **$263.0M**
- YTD Spend: **$157.5M**
- Utilization: **59.9%** — approximately on track for the March 2026 point-in-time
- Active Projects: **5** clinical pipeline studies

Note the Active Alerts panel in the lower right. Two High-severity alerts are visible:
- ONC-RD Equipment: 19.4% over plan
- REG-AFF Consulting: 40.0% over plan

Scroll down to the Department Utilization chart. Point out that Regulatory Affairs is running ahead of the annual utilization curve, consistent with the alert above.

**Talking point:** "This is the full portfolio picture — $263M across 6 departments — in one screen. No spreadsheet refresh required."

---

### Step 2 — Investigate the Alerts (45 seconds)

Navigate to **Budget Management → Variance Heatmap**.

The heatmap renders immediately. Two cells are red:
- Row: Oncology R&D / Column: Equipment — red, 19.4% over
- Row: Regulatory Affairs / Column: Consulting — red, 40.0% over

Click the REG-AFF Consulting cell. The drill-through shows three transactions totaling $1.68M vs. a $1.2M budget. The largest transaction is a $320K consulting invoice from Parexel dated February 14, 2026 — confirming the unplanned regulatory strategy engagement.

**Talking point:** "The analyst used to find this by opening 6 Excel files and comparing columns. This is a 10-second drill-through."

---

### Step 3 — Run AI Variance Analysis (90 seconds)

Navigate to **AI Intelligence Center**.

Select **Budget Variance Analyst** and click **Run Analysis**.

The agent executes against the demo dataset. Within approximately 15 seconds, a structured analysis report appears covering:
- 2 critical variances (ONC-RD Equipment, REG-AFF Consulting) with root cause explanations
- 1 favorable variance (Commercial Travel) with reallocation recommendation
- Overall portfolio assessment: on plan at the YTD level, with 2 departments requiring action

**Talking point:** "This narrative used to take a senior analyst 2 hours to write. The agent produced it in 15 seconds, and it's accurate to the transaction level."

---

### Step 4 — Clinical Pipeline View (45 seconds)

Navigate to **Clinical Pipeline**.

The five active projects are displayed as cards. Locate **OMC-2001 (Phase III, NSCLC)**:
- Budget: $120.0M — the single largest project in the portfolio
- YTD Actual: $68.4M (57.0%)
- Enrollment: 847 / 1,200 patients (70.6%)
- Risk Badge: **HIGH**

Click the project to expand. The enrollment velocity chart shows a declining trend: the system enrolled 52 patients/month in Q4 2025 but only 38/month in Q1 2026.

**Talking point:** "This is a $120M project running at HIGH risk. The enrollment slowdown has a specific dollar consequence — let's ask the forecaster."

---

### Step 5 — Run Risk Assessment (60 seconds)

Return to **AI Intelligence Center**.

Select **R&D Risk Assessor** and click **Run Assessment**.

The agent returns the portfolio risk scorecard within ~15 seconds:
- Portfolio Risk Score: **65 / 100**
- OMC-1001: HIGH risk (72/100) — enrollment delays at 3 sites
- OMC-2001: HIGH risk (71/100) — enrollment velocity 27% below plan, projected $1.8M–$4.2M full-year impact
- OMC-3001: MEDIUM risk (55/100) — NDA CMC resubmission likely
- OMC-4001: MEDIUM risk (48/100) — interim analysis decision point in Q3
- OMC-5001: LOW risk (28/100) — on track

**Talking point:** "The CFO now has a probability-weighted view of every dollar at risk in the clinical portfolio. This is the conversation that used to happen quarterly, if at all. Now it's available on demand."

---

**Total demo duration:** ~5 minutes
**Core message delivered:** Real-time, AI-driven portfolio intelligence replacing days of manual analysis.

---

## 7. Roadmap

PharmaBudget AI was built as a validated POC. The following roadmap reflects the path from POC to enterprise-grade deployment.

### Phase 1 — POC with Demo Data (Current State) ✅

| Deliverable | Status |
|---|---|
| FastAPI backend with SQLite | Complete |
| 5 CrewAI agents (Demo Mode) | Complete |
| Streamlit frontend (6 modules) | Complete |
| $263M demo portfolio loaded | Complete |
| Live Mode (claude-sonnet-4-5-20251001) | Complete |
| Unit and integration tests | Complete |

**Milestone:** POC demonstrated to Finance and Clinical Operations leadership. Approval to proceed to Phase 2 pending.

---

### Phase 2 — Enterprise Integration (Q3–Q4 2026)

| Initiative | Description | Value |
|---|---|---|
| SAP S/4HANA connector | Real-time GL data feed; eliminate manual transaction entry | Single source of truth with ERP |
| Oracle Cloud Financials connector | Alternate ERP for companies on Oracle stack | Broader market addressability |
| SSO / SAML 2.0 | Enterprise identity integration (Okta, Azure AD) | Security compliance for enterprise deployment |
| Role-based access control | CFO, Analyst, Read-Only, Admin roles with data segmentation | Data governance requirement for multi-department use |
| PostgreSQL migration | Replace SQLite with production-grade database | Required for concurrent multi-user access |

---

### Phase 3 — Multi-Entity & Multi-Currency (Q1–Q2 2027)

| Initiative | Description |
|---|---|
| Multi-currency support | USD, EUR, GBP, JPY with daily FX rate feeds; FX impact reporting |
| Multi-entity consolidation | Intercompany eliminations; subsidiary roll-up to group P&L |
| Transfer pricing integration | Intragroup R&D cost-sharing agreements tracked automatically |
| Regional compliance modules | EU MDR financial reporting, EFPIA disclosure (European Sunshine Act) |

---

### Phase 4 — Predictive Intelligence (Q3–Q4 2027)

| Initiative | Description |
|---|---|
| Enrollment prediction model | ML model trained on historical site-level enrollment data to predict completion dates with confidence intervals |
| Real-time CRO data feeds | Direct API integration with Covance, ICON, Medidata for live trial cost accruals |
| Dynamic reforecast engine | Monthly automated reforecast based on current run rate, replacing quarterly manual reforecast cycle |
| Competitive intelligence layer | Integration of public FDA calendar data for competitive trial landscape context |

---

### Phase 5 — Board-Ready Automation & Compliance (2028)

| Initiative | Description |
|---|---|
| Automated board reporting | One-click generation of fully formatted board-level budget package (PDF/PowerPoint) |
| SOX audit trail | Immutable, timestamped audit log for all budget entries, amendments, and approvals |
| Automated Open Payments filing | Direct data preparation for CMS Open Payments submission (Sunshine Act) |
| Integrated scenario planning | Board-level sensitivity analysis: "What if OMC-2001 fails Phase III?" full portfolio financial impact |

---

## 8. Success Metrics

The following metrics define success for PharmaBudget AI deployment. Baseline values represent current state (pre-deployment); targets represent 12-month post-deployment goals.

### Operational Efficiency

| Metric | Baseline | Target | Measurement Method |
|---|---|---|---|
| Variance detection lag | 30–45 days (month-end close) | Real-time (same-day) | Time from transaction posting to Finance team awareness |
| Budget report preparation time | 2 working days per cycle | 30 minutes per cycle | Time-tracked by Finance team |
| Analyst hours on variance reconciliation | 8 hours/week per FTE | 1 hour/week per FTE | Time tracking system |
| Reforecast cycle frequency | Quarterly | Monthly (automated) | Number of reforecasts completed per year |
| Time from board request to report delivery | 4–6 hours | 15 minutes | Measured by request-to-delivery timestamps |

### Financial Accuracy

| Metric | Baseline | Target | Measurement Method |
|---|---|---|---|
| Year-end budget variance (vs. original plan) | 12–18% (industry average) | <5% | Actual vs. approved budget at December 31 |
| Clinical trial cost forecast accuracy (90-day horizon) | ±25% | ±10% | Forecast vs. actual at 90-day mark |
| Commitment vs. actual gap | $8–12M untracked | <$2M | ATC balance accuracy audit |
| Budget amendment lead time | 3–4 weeks (reactive) | 1 week (proactive, AI-flagged) | Days from trigger event to approved amendment |

### Compliance

| Metric | Baseline | Target | Measurement Method |
|---|---|---|---|
| Compliance audit financial findings | 3–5 per year | 0 per year | Internal audit and external audit findings |
| Sunshine Act threshold breaches | 2–3 per year (discovered at year-end) | 0 (prevented in real time) | Comparison of Open Payments vs. internal records |
| FDA fee payment on-time rate | 98% (2 near-misses in 5 years) | 100% | Payment date vs. PDUFA deadline |
| SOX control deficiencies | 1–2 per year | 0 per year | SOX testing results |

### User Adoption

| Metric | Baseline | Target | Measurement Method |
|---|---|---|---|
| Weekly active users (Finance + Clinical) | N/A (new system) | >80% of licensed users | Application usage logs |
| AI analysis runs per month | N/A | >50 (across all agents) | API call logs |
| User satisfaction (NPS) | N/A | >40 | Quarterly in-app survey |
| Dashboard as primary reporting tool | 0% (all Excel today) | >90% of monthly reporting cycles | Self-reported by department heads |

---

## Appendix A — Agent Summary Reference

| Agent | Domain | Key Output | Typical Run Time |
|---|---|---|---|
| Budget Variance Analyst | Variance detection & explanation | Ranked variance list with root cause narratives | ~10–15 seconds |
| Clinical Trial Forecaster | Forward-looking trial cost projection | Per-project overspend forecast with scenario range | ~12–18 seconds |
| Regulatory Compliance Monitor | Compliance risk quantification | Compliance score, exposure flags, deadline calendar | ~10–12 seconds |
| Budget Optimization Strategist | Cost reduction & reallocation | Savings opportunities ranked by magnitude and confidence | ~15–20 seconds |
| R&D Risk Assessor | Portfolio risk scoring | Risk scorecard with probability-weighted financial exposure | ~12–15 seconds |

---

## Appendix B — Portfolio Reference Data

| Department | FY2026 Budget | YTD Actual (Mar 2026) | Utilization |
|---|---|---|---|
| Oncology R&D | $85.0M | $52.3M | 61.5% |
| Clinical Operations | $72.0M | $41.8M | 58.1% |
| Regulatory Affairs | $18.5M | $12.4M | 67.0% |
| Commercial | $35.0M | $19.2M | 54.9% |
| Manufacturing | $28.5M | $17.6M | 61.8% |
| Medical Affairs | $24.0M | $14.2M | 59.2% |
| **Total** | **$263.0M** | **$157.5M** | **59.9%** |

| Project | Phase | Indication | Budget | YTD Spend | Risk |
|---|---|---|---|---|---|
| OMC-1001 | Phase I | Solid Tumors | $8.5M | $4.2M | HIGH |
| OMC-2001 | Phase III | Non-Small Cell Lung Cancer | $120.0M | $68.4M | HIGH |
| OMC-3001 | NDA Filing | Breast Cancer | $25.0M | $18.7M | MEDIUM |
| OMC-4001 | Phase II | Colorectal Cancer | $42.0M | $19.8M | MEDIUM |
| OMC-5001 | Phase I | Rare Disease | $12.0M | $4.1M | LOW |

---

*PharmaBudget AI — Built with OMC multi-agent pipeline + CrewAI + claude-sonnet-4-5-20251001*
*Document version 1.0 — March 21, 2026*
