import os
import json
import logging
from concurrent.futures import ThreadPoolExecutor

try:
    from crewai import Crew, Task, Process
    _CREWAI_AVAILABLE = True
except ImportError:
    _CREWAI_AVAILABLE = False

try:
    from backend.agents.agent_definitions import (
        get_variance_analyst,
        get_clinical_forecaster,
        get_compliance_monitor,
        get_optimization_strategist,
        get_risk_assessor,
    )
except ImportError:
    pass

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=3)

# ---------------------------------------------------------------------------
# Realistic demo results – returned when no ANTHROPIC_API_KEY is configured
# ---------------------------------------------------------------------------

DEMO_RESULTS: dict = {
    "variance": {
        "summary": (
            "Q2 2025 budget variance analysis flagged 3 line items exceeding the ±10% "
            "threshold. Oncology R&D Equipment is 19.4% over plan driven by an unbudgeted "
            "Thermo Fisher instrument purchase. Regulatory Affairs Consulting is 40.0% over "
            "plan due to unexpected FDA query responses requiring external counsel. "
            "G&A IT Systems is 65.6% under-utilized pending a delayed ERP migration."
        ),
        "analysis_date": "2025-07-01",
        "fiscal_year": 2025,
        "period": "Q2 YTD",
        "total_budget_reviewed_usd": 263_700_000,
        "total_actual_spent_usd": 157_200_000,
        "overall_variance_pct": -5.8,
        "flags": [
            {
                "department": "Oncology R&D",
                "line_item": "Equipment",
                "budget_usd": 6_200_000,
                "actual_usd": 7_400_000,
                "variance_usd": 1_200_000,
                "variance_pct": 19.4,
                "direction": "OVERSPEND",
                "severity": "High",
                "root_cause": (
                    "Unplanned Thermo Fisher mass spectrometer acquisition ($1.2M) to support "
                    "OMC-1001 Phase II biomarker program; approved outside normal capex cycle."
                ),
                "recommended_action": (
                    "1) Seek retrospective budget transfer from contingency reserve. "
                    "2) Enforce capex pre-approval gate for items >$250K. "
                    "3) Evaluate leasing vs. purchasing for remaining 2025 equipment needs."
                ),
            },
            {
                "department": "Regulatory Affairs",
                "line_item": "Consulting",
                "budget_usd": 3_500_000,
                "actual_usd": 4_900_000,
                "variance_usd": 1_400_000,
                "variance_pct": 40.0,
                "direction": "OVERSPEND",
                "severity": "High",
                "root_cause": (
                    "FDA issued 14 additional information requests for OMC-5001 NDA; each "
                    "response required outside regulatory counsel at ~$100K per response."
                ),
                "recommended_action": (
                    "1) Release $1.5M from Regulatory Affairs Personnel underspend to cover "
                    "consulting overage. "
                    "2) Pre-negotiate FDA response retainer with primary regulatory counsel "
                    "firm to reduce per-engagement costs by ~20%."
                ),
            },
            {
                "department": "G&A",
                "line_item": "IT Systems",
                "budget_usd": 3_200_000,
                "actual_usd": 1_100_000,
                "variance_usd": -2_100_000,
                "variance_pct": -65.6,
                "direction": "UNDER_UTILIZATION",
                "severity": "Medium",
                "root_cause": (
                    "ERP cloud migration (Veeva Vault) delayed 2 quarters; vendor contract "
                    "execution pushed to Q3 2025."
                ),
                "recommended_action": (
                    "1) Reforecast IT spend to $1.6M for FY2025; reallocate $1.6M to "
                    "Oncology R&D Equipment and Clinical Operations Site Costs. "
                    "2) Lock Q3 vendor contract execution date with penalty clause."
                ),
            },
        ],
        "departments_in_compliance": [
            "CARD-RD Personnel",
            "CARD-RD CRO Contracts",
            "CLIN-OPS Site Costs",
            "CLIN-OPS Patient Stipends",
            "DRUG-MFG API Production",
        ],
        "cfO_narrative": (
            "Overall portfolio spend is tracking 5.8% below plan YTD, providing a $15.3M "
            "buffer. However, two high-severity variances in Oncology Equipment (+19%) and "
            "Regulatory Consulting (+40%) require immediate budget realignment before Q3 "
            "close. Recommend convening a Budget Review Committee by July 15 to approve "
            "inter-department transfers."
        ),
    },

    "forecast": {
        "summary": (
            "OMC-2001 Phase III PCSK9 Inhibitor 3-month forward forecast (Aug–Oct 2025) "
            "projects total spend of $14.82M against a $14.5M plan, a projected overspend "
            "of $318K (+2.2%). The primary driver is accelerating enrollment at 3 new EU "
            "sites triggering unplanned site activation costs in August."
        ),
        "project": "OMC-2001",
        "compound": "PCSK9 Inhibitor",
        "phase": "Phase III",
        "therapeutic_area": "Cardiology",
        "forecast_generated": "2025-07-01",
        "forecast_period": "2025-08 to 2025-10",
        "total_budget_remaining_usd": 78_300_000,
        "ytd_spent_usd": 41_700_000,
        "forecast_3m_plan_usd": 14_500_000,
        "forecast_3m_projected_usd": 14_818_000,
        "forecast_3m_variance_usd": 318_000,
        "forecast_3m_variance_pct": 2.2,
        "monthly_breakdown": [
            {
                "month": "2025-08",
                "plan_usd": 4_800_000,
                "forecast_usd": 5_243_000,
                "variance_usd": 443_000,
                "variance_pct": 9.2,
                "key_drivers": [
                    "3 new EU site activations ($135K × 3 = $405K)",
                    "Covance CRO Aug invoice ($4.2M standard)",
                    "Lonza API release payment ($638K milestone)",
                ],
            },
            {
                "month": "2025-09",
                "plan_usd": 4_900_000,
                "forecast_usd": 4_827_000,
                "variance_usd": -73_000,
                "variance_pct": -1.5,
                "key_drivers": [
                    "Enrollment tracking 98% of target (favorable)",
                    "CRO data management $2.1M",
                    "Patient stipends 312 active patients × $850/month = $265K",
                ],
            },
            {
                "month": "2025-10",
                "plan_usd": 4_800_000,
                "forecast_usd": 4_748_000,
                "variance_usd": -52_000,
                "variance_pct": -1.1,
                "key_drivers": [
                    "Enrollment plateau; monitoring visits stabilize",
                    "Interim analysis biostatistics $380K",
                    "Site management $1.4M",
                ],
            },
        ],
        "enrollment_forecast": {
            "current_enrolled": 487,
            "target_enrollment": 620,
            "projected_enrollment_complete": "2025-11-15",
            "enrollment_rate_per_month": 44,
            "enrollment_curve": "S-curve; plateau expected Oct 2025",
        },
        "risks": [
            {
                "risk": "EU site activation costs exceed estimate by 15%",
                "probability": 0.35,
                "impact_usd": 182_000,
                "probability_weighted_usd": 63_700,
            },
            {
                "risk": "Protocol deviation requiring unplanned site management visit",
                "probability": 0.20,
                "impact_usd": 220_000,
                "probability_weighted_usd": 44_000,
            },
        ],
        "recommendation": (
            "Approve $350K contingency release to cover August site activation overage. "
            "September and October are forecast to recover partially. Full-year OMC-2001 "
            "budget remains within 1.4% of plan."
        ),
    },

    "compliance": {
        "summary": (
            "Compliance audit score: 78/100. Two priority flags identified: (1) Sunshine Act "
            "aggregate HCP payment exposure of $340K approaching reportable threshold for 3 "
            "investigators; (2) PDUFA fee payment timing risk for OMC-5001 NDA submission. "
            "No SOX control failures detected. Immediate action required on both flags."
        ),
        "audit_date": "2025-07-01",
        "fiscal_year": 2025,
        "overall_score": 78,
        "score_breakdown": {
            "sunshine_act_compliance": 62,
            "fda_fee_management": 71,
            "gcp_financial_compliance": 90,
            "sox_internal_controls": 95,
            "rd_tax_credit_categorization": 82,
        },
        "flags": [
            {
                "flag_id": "COMP-2025-001",
                "regulation": "Sunshine Act (42 U.S.C. § 1320a-7h)",
                "severity": "High",
                "title": "HCP Aggregate Payment Threshold Approaching",
                "detail": (
                    "Three principal investigators (Dr. Chen – $112K, Dr. Patel – $118K, "
                    "Dr. Müller – $110K) have aggregate payments totaling $340K in H1 2025. "
                    "The $10 de minimis threshold has been exceeded; all payments are "
                    "reportable. Current tracking system has a 45-day lag; Q2 payments have "
                    "not yet been submitted to the Open Payments CMS portal."
                ),
                "regulatory_deadline": "2025-07-31",
                "required_action": (
                    "1) Submit Open Payments report by July 31. "
                    "2) Implement automated monthly HCP payment reconciliation in Veeva. "
                    "3) Legal review of $340K total against research payment vs. transfer "
                    "of value classification."
                ),
                "financial_exposure_usd": 340_000,
                "penalty_risk_usd": 150_000,
            },
            {
                "flag_id": "COMP-2025-002",
                "regulation": "PDUFA VII (21 U.S.C. § 379h)",
                "severity": "High",
                "title": "PDUFA Application Fee Payment Timing Risk",
                "detail": (
                    "OMC-5001 NDA submission is planned for Q3 2025. The FY2025 PDUFA "
                    "application fee is $4,197,169. Budget line REG-AFF/FDA User Fees shows "
                    "$4,197,169 allocated and $4,197,169 actual – confirmed paid. However, "
                    "the program fee ($380,421) for OMC-1001 facility renewal has NOT been "
                    "budgeted in the current fiscal year plan, creating a $380K unbudgeted "
                    "obligation."
                ),
                "regulatory_deadline": "2025-10-01",
                "required_action": (
                    "1) Immediately budget $380,421 for OMC-1001 PDUFA program fee. "
                    "2) Confirm wire transfer instructions with FDA PDUFA fee coordinator. "
                    "3) Add PDUFA program fee calendar reminder to regulatory finance calendar."
                ),
                "financial_exposure_usd": 380_421,
                "penalty_risk_usd": 0,
                "note": "Late payment results in NDA refusal to file – operational risk.",
            },
        ],
        "clean_areas": [
            {
                "area": "GCP Financial Compliance (ICH E6 R2)",
                "score": 90,
                "notes": "All site payment records auditable; investigator grant agreements current.",
            },
            {
                "area": "SOX Internal Controls",
                "score": 95,
                "notes": "Segregation of duties maintained; no material weaknesses identified.",
            },
        ],
        "rd_tax_credit_opportunity_usd": 12_400_000,
        "rd_tax_credit_notes": (
            "Approximately $62M of QREs identified for 179C/41 R&D tax credit. Estimated "
            "credit value $12.4M at 20% rate. Recommend engaging tax counsel for Section 41 "
            "documentation package before year-end."
        ),
    },

    "optimization": {
        "summary": (
            "Portfolio optimization analysis identified $18.5M in actionable savings "
            "opportunities (9.7% of remaining FY2025 R&D budget). Three primary levers: "
            "CRO vendor consolidation ($8.2M), IT budget reallocation ($2.1M), and API "
            "supply chain vendor renegotiation ($8.2M). All recommendations are "
            "implementation-ready within 60 days."
        ),
        "analysis_date": "2025-07-01",
        "total_remaining_budget_usd": 190_500_000,
        "total_savings_identified_usd": 18_500_000,
        "savings_as_pct_remaining_budget": 9.7,
        "opportunities": [
            {
                "opportunity_id": "OPT-001",
                "category": "CRO Vendor Consolidation",
                "current_state": (
                    "OMC portfolio uses 7 CRO vendors across Oncology and Cardiology programs. "
                    "Annual CRO spend is $70M. Fragmentation drives 12-18% cost premium vs. "
                    "preferred-provider agreements."
                ),
                "recommendation": (
                    "Consolidate to 2 preferred CROs (Covance + ICON) with volume-based "
                    "pricing tiers. Negotiate master service agreements with 15% volume "
                    "discount on committed work orders >$10M."
                ),
                "savings_usd": 8_200_000,
                "savings_pct": 11.7,
                "implementation_timeline_weeks": 8,
                "complexity": "Medium",
                "risk": "Low – existing relationships with both CROs; legal review of 5 contracts needed.",
                "npv_impact_usd": 24_600_000,
            },
            {
                "opportunity_id": "OPT-002",
                "category": "IT Budget Reallocation",
                "current_state": (
                    "G&A IT Systems shows $2.1M of unspent budget due to ERP migration delay. "
                    "Funds are stranded in G&A cost center, unavailable to R&D."
                ),
                "recommendation": (
                    "Reallocate $1.6M to Oncology R&D Equipment ($1.2M to cover overage) and "
                    "Clinical Operations Site Costs ($400K for 3 additional EU sites). "
                    "Retain $500K in IT reserve for Q3 ERP go-live support costs."
                ),
                "savings_usd": 2_100_000,
                "savings_pct": 65.6,
                "implementation_timeline_weeks": 2,
                "complexity": "Low",
                "risk": "Low – straightforward budget transfer; Finance approval required.",
                "npv_impact_usd": 2_100_000,
            },
            {
                "opportunity_id": "OPT-003",
                "category": "API Supply Chain Vendor Renegotiation",
                "current_state": (
                    "DRUG-MFG API Production budget is $55M; YTD actual is $28.5M (51.8% "
                    "utilized). Single-source dependency on Lonza for OMC-2001 API gives "
                    "Lonza pricing leverage; current rates are 8-10% above market benchmarks."
                ),
                "recommendation": (
                    "1) Issue RFP to 3 qualified API CMOs (Samsung Biologics, Wuxi Biologics, "
                    "Patheon) for OMC-2001 API manufacture to create competitive pressure. "
                    "2) Renegotiate Lonza agreement targeting 8% reduction on remaining 2025 "
                    "batches ($26.5M remaining = $2.1M savings). "
                    "3) Dual-source OMC-1001 API to reduce supply risk and improve pricing."
                ),
                "savings_usd": 8_200_000,
                "savings_pct": 14.9,
                "implementation_timeline_weeks": 12,
                "complexity": "High",
                "risk": "Medium – technology transfer risk; requires CMC team engagement.",
                "npv_impact_usd": 41_000_000,
            },
        ],
        "prioritization_matrix": {
            "quick_wins": ["OPT-002"],
            "strategic_priorities": ["OPT-001", "OPT-003"],
            "total_90_day_savings_usd": 10_300_000,
        },
        "portfolio_npv_improvement_usd": 67_700_000,
        "recommendation": (
            "Initiate OPT-002 immediately (2-week execution). Launch CRO RFP process (OPT-001) "
            "in parallel. Begin API vendor engagement (OPT-003) in Q3. Combined, these "
            "actions improve portfolio NPV by ~$67.7M on a risk-adjusted basis."
        ),
    },

    "risk": {
        "summary": (
            "Portfolio financial risk score: 65/100 (Elevated). Two High-risk programs "
            "identified: OMC-1001 (Phase II enrollment delays increasing burn rate by est. "
            "$4.2M) and OMC-3001 (competitive threat from 3 approved PD-L1 antibodies "
            "threatening commercial NPV). Immediate risk mitigation actions recommended for "
            "both programs."
        ),
        "assessment_date": "2025-07-01",
        "fiscal_year": 2025,
        "portfolio_risk_score": 65,
        "risk_score_interpretation": "Elevated – active risk mitigation required for 2 programs",
        "portfolio_summary": {
            "total_pipeline_investment_usd": 280_000_000,
            "probability_adjusted_value_usd": 168_000_000,
            "value_at_risk_usd": 112_000_000,
            "expected_loss_90_day_usd": 8_400_000,
        },
        "program_risk_register": [
            {
                "project_code": "OMC-1001",
                "project_name": "Kinase Inhibitor",
                "phase": "Phase II",
                "risk_level": "High",
                "risk_score": 78,
                "primary_risks": [
                    {
                        "risk_type": "Enrollment Delay",
                        "description": (
                            "Phase II enrollment is 23% behind schedule (487 enrolled vs. "
                            "635 target at 18-month mark). Site activation at 8 of 12 "
                            "planned sites. Estimated 4-month delay to primary endpoint."
                        ),
                        "probability": 0.75,
                        "financial_impact_usd": 5_600_000,
                        "probability_weighted_impact_usd": 4_200_000,
                        "mitigation": (
                            "Activate 4 backup sites; offer patient recruitment support "
                            "budget ($180K). Add protocol screen failure analysis."
                        ),
                    },
                    {
                        "risk_type": "PoTS (Probability of Technical Success)",
                        "description": "Phase II interim analysis pending; historical kinase inhibitor PoTS 35-45%.",
                        "probability": 0.60,
                        "financial_impact_usd": 85_000_000,
                        "probability_weighted_impact_usd": 51_000_000,
                        "mitigation": (
                            "Pre-specified interim analysis go/no-go criteria agreed with "
                            "FDA. Decision gate Q4 2025."
                        ),
                    },
                ],
                "total_probability_weighted_risk_usd": 55_200_000,
                "recommended_action": (
                    "Activate contingency enrollment plan immediately. Commission external "
                    "CRO site feasibility assessment for 4 backup sites within 30 days."
                ),
            },
            {
                "project_code": "OMC-2001",
                "project_name": "PCSK9 Inhibitor",
                "phase": "Phase III",
                "risk_level": "Medium",
                "risk_score": 48,
                "primary_risks": [
                    {
                        "risk_type": "Competitive Landscape",
                        "description": (
                            "Inclisiran (Novartis) and evolocumab (Amgen) already approved. "
                            "Differentiation depends on Phase III superiority data vs. "
                            "evolocumab. Risk of label limitation if non-inferiority only."
                        ),
                        "probability": 0.30,
                        "financial_impact_usd": 40_000_000,
                        "probability_weighted_impact_usd": 12_000_000,
                        "mitigation": "Ensure superiority endpoint powered at 90%; engage KOL advisory board.",
                    },
                ],
                "total_probability_weighted_risk_usd": 12_000_000,
                "recommended_action": "Continue as planned; monitor interim analysis data.",
            },
            {
                "project_code": "OMC-3001",
                "project_name": "PD-L1 Antibody",
                "phase": "Phase I",
                "risk_level": "High",
                "risk_score": 72,
                "primary_risks": [
                    {
                        "risk_type": "Competitive Threat / Market Crowding",
                        "description": (
                            "PD-L1/PD-1 class has 3 approved agents (pembrolizumab, "
                            "nivolumab, atezolizumab) plus 15+ in Phase II/III. "
                            "Differentiation strategy (CNS penetration) unproven in humans. "
                            "Phase I safety data read-out Q4 2025 is critical go/no-go."
                        ),
                        "probability": 0.55,
                        "financial_impact_usd": 35_000_000,
                        "probability_weighted_impact_usd": 19_250_000,
                        "mitigation": (
                            "Limit Phase I investment to $8M until CNS biomarker data "
                            "available. Pre-negotiate Phase II CRO options contingent on "
                            "Phase I success."
                        ),
                    },
                ],
                "total_probability_weighted_risk_usd": 19_250_000,
                "recommended_action": (
                    "Cap spend at $8M pending Q4 2025 Phase I data. Prepare portfolio "
                    "decision tree: advance, partner, or discontinue."
                ),
            },
            {
                "project_code": "OMC-4001",
                "project_name": "ACE2 Modulator",
                "phase": "Preclinical",
                "risk_level": "Low",
                "risk_score": 28,
                "primary_risks": [
                    {
                        "risk_type": "Preclinical Attrition",
                        "description": "Standard preclinical attrition risk; IND-enabling studies ongoing.",
                        "probability": 0.40,
                        "financial_impact_usd": 18_000_000,
                        "probability_weighted_impact_usd": 7_200_000,
                        "mitigation": "Stage-gated IND-enabling package; milestone-based spend authorization.",
                    },
                ],
                "total_probability_weighted_risk_usd": 7_200_000,
                "recommended_action": "No immediate action; maintain standard stage-gate oversight.",
            },
            {
                "project_code": "OMC-5001",
                "project_name": "NDA Filing",
                "phase": "NDA/BLA",
                "risk_level": "Medium",
                "risk_score": 42,
                "primary_risks": [
                    {
                        "risk_type": "Regulatory Review Timeline",
                        "description": (
                            "FDA PDUFA goal date 10 months post-submission. Risk of Complete "
                            "Response Letter (CRL) requiring additional data. Consulting "
                            "overspend already $1.4M over budget."
                        ),
                        "probability": 0.25,
                        "financial_impact_usd": 8_000_000,
                        "probability_weighted_impact_usd": 2_000_000,
                        "mitigation": (
                            "Retain regulatory counsel retainer; prepare CRL response "
                            "readiness plan; pre-brief FDA via Type B meeting."
                        ),
                    },
                ],
                "total_probability_weighted_risk_usd": 2_000_000,
                "recommended_action": "Initiate Type B meeting request; prepare CRL contingency plan.",
            },
        ],
        "monte_carlo_summary": {
            "simulations_run": 10000,
            "p10_portfolio_cost_usd": 245_000_000,
            "p50_portfolio_cost_usd": 280_000_000,
            "p90_portfolio_cost_usd": 328_000_000,
            "probability_within_budget": 0.62,
        },
    },
}


def _get_task_description(analysis_type: str, context_data: dict) -> str:
    context_json = json.dumps(context_data, indent=2, default=str)

    descriptions = {
        "variance": (
            "Perform a comprehensive budget variance analysis for the pharmaceutical portfolio "
            "using the following financial context data.\n\n"
            "CONTEXT DATA:\n{context}\n\n"
            "Instructions:\n"
            "1. Identify all budget line items with variance >10% (over or under plan).\n"
            "2. Quantify each variance in absolute USD and percentage terms.\n"
            "3. Provide root cause analysis for each flagged variance.\n"
            "4. Recommend specific corrective actions with owners and timelines.\n"
            "5. Write a CFO-ready executive narrative (3-4 sentences).\n"
            "6. Return your analysis as a structured JSON object with keys: summary, flags, "
            "departments_in_compliance, cfo_narrative, analysis_date, fiscal_year, period, "
            "total_budget_reviewed_usd, total_actual_spent_usd, overall_variance_pct."
        ),
        "forecast": (
            "Produce a 3-month forward-looking spend forecast for the clinical trial portfolio "
            "using the following financial and operational context data.\n\n"
            "CONTEXT DATA:\n{context}\n\n"
            "Instructions:\n"
            "1. Build month-by-month forecasts for the next 3 months.\n"
            "2. Account for enrollment S-curves, site activation timelines, and CRO milestone "
            "payment schedules.\n"
            "3. Identify the top 3 cost drivers per month.\n"
            "4. Quantify probability-weighted forecast risks.\n"
            "5. Return structured JSON with keys: summary, project, phase, forecast_period, "
            "forecast_3m_plan_usd, forecast_3m_projected_usd, forecast_3m_variance_usd, "
            "monthly_breakdown, enrollment_forecast, risks, recommendation."
        ),
        "compliance": (
            "Conduct a regulatory financial compliance audit of the pharmaceutical budget "
            "using the following data.\n\n"
            "CONTEXT DATA:\n{context}\n\n"
            "Instructions:\n"
            "1. Audit against: Sunshine Act HCP payment thresholds, PDUFA fee obligations, "
            "ICH E6 R2 GCP financial requirements, SOX internal controls.\n"
            "2. Assign a compliance score 0-100 with sub-scores by regulation.\n"
            "3. Flag any issues with regulatory deadline, required action, and financial exposure.\n"
            "4. Identify R&D tax credit opportunities.\n"
            "5. Return structured JSON with keys: summary, overall_score, score_breakdown, "
            "flags, clean_areas, rd_tax_credit_opportunity_usd, rd_tax_credit_notes, audit_date."
        ),
        "optimization": (
            "Identify budget optimization opportunities across the pharmaceutical R&D portfolio "
            "using the following financial data.\n\n"
            "CONTEXT DATA:\n{context}\n\n"
            "Instructions:\n"
            "1. Identify 3-5 specific cost reduction or reallocation opportunities.\n"
            "2. Quantify savings in USD and as % of relevant budget.\n"
            "3. Assess implementation complexity and risk for each opportunity.\n"
            "4. Calculate NPV impact of each optimization.\n"
            "5. Prioritize into quick wins vs. strategic priorities.\n"
            "6. Return structured JSON with keys: summary, total_savings_identified_usd, "
            "savings_as_pct_remaining_budget, opportunities, prioritization_matrix, "
            "portfolio_npv_improvement_usd, recommendation."
        ),
        "risk": (
            "Assess financial risk across the pharmaceutical R&D pipeline using the following "
            "portfolio and budget data.\n\n"
            "CONTEXT DATA:\n{context}\n\n"
            "Instructions:\n"
            "1. Assess each active program using: PoTS (Probability of Technical Success), "
            "enrollment/timeline risks, competitive threats, patent cliff exposure.\n"
            "2. Build a probability-weighted risk register for each program.\n"
            "3. Assign risk levels (Low/Medium/High) and risk scores (0-100).\n"
            "4. Run a Monte Carlo summary: P10/P50/P90 portfolio cost scenarios.\n"
            "5. Return structured JSON with keys: summary, portfolio_risk_score, "
            "portfolio_summary, program_risk_register, monte_carlo_summary, assessment_date."
        ),
    }

    template = descriptions.get(
        analysis_type,
        "Analyze the following pharmaceutical budget data and provide insights.\n\nCONTEXT DATA:\n{context}",
    )
    return template.format(context=context_json)


def run_analysis_crew(analysis_type: str, context_data: dict, result_id: int) -> None:
    """Execute CrewAI analysis and persist result to the database."""
    from backend.database import SessionLocal
    from backend.models import AIAnalysisResult

    db = SessionLocal()
    try:
        # 支持千问 API 或 Anthropic API，任一有效即进入 live 模式
        api_key = (
            os.getenv("QWEN_API_KEY", "").strip()
            or os.getenv("ANTHROPIC_API_KEY", "").strip()
        )

        if not api_key:
            # --- Demo mode: return canned realistic data ---
            logger.info(
                "No API key set; using demo results for analysis_type=%s result_id=%d",
                analysis_type,
                result_id,
            )
            result = DEMO_RESULTS.get(analysis_type, {"summary": "Demo result not available."})
        else:
            # --- Live mode: run CrewAI ---
            agent_factory = {
                "variance": get_variance_analyst,
                "forecast": get_clinical_forecaster,
                "compliance": get_compliance_monitor,
                "optimization": get_optimization_strategist,
                "risk": get_risk_assessor,
            }
            factory_fn = agent_factory.get(analysis_type)
            if factory_fn is None:
                raise ValueError(f"Unknown analysis_type: {analysis_type!r}")

            agent = factory_fn()
            task_description = _get_task_description(analysis_type, context_data)

            task = Task(
                description=task_description,
                agent=agent,
                expected_output=(
                    "A valid JSON object containing the analysis results with all required "
                    "fields as described in the task instructions."
                ),
            )

            crew = Crew(
                agents=[agent],
                tasks=[task],
                process=Process.sequential,
                verbose=False,
            )

            raw_output = crew.kickoff()

            # CrewAI returns a CrewOutput object; extract the string result
            output_str = str(raw_output).strip()

            # Attempt to parse as JSON; fall back to wrapping in a dict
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

        # --- Persist result ---
        record = db.query(AIAnalysisResult).filter(AIAnalysisResult.id == result_id).first()
        if record:
            record.status = "complete"
            record.result_json = json.dumps(result)
            record.summary = result.get("summary", "")
            db.commit()
        else:
            logger.warning("AIAnalysisResult id=%d not found; cannot persist result.", result_id)

    except Exception as exc:
        logger.exception(
            "Error running analysis crew for analysis_type=%s result_id=%d: %s",
            analysis_type,
            result_id,
            exc,
        )
        try:
            record = db.query(AIAnalysisResult).filter(AIAnalysisResult.id == result_id).first()
            if record:
                record.status = "error"
                record.summary = str(exc)
                db.commit()
        except Exception as inner_exc:
            logger.exception("Failed to persist error state: %s", inner_exc)
    finally:
        db.close()


def schedule_crew_run(analysis_type: str, context_data: dict, result_id: int) -> None:
    """Submit a crew run to the background ThreadPoolExecutor."""
    _executor.submit(run_analysis_crew, analysis_type, context_data, result_id)
