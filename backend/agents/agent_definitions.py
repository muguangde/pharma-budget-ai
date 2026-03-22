import os
from crewai import Agent, LLM

# 千问 API（DashScope OpenAI 兼容模式）
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-plus")


def get_llm() -> LLM:
    """返回 CrewAI LLM（千问 qwen-plus via DashScope OpenAI 兼容接口）"""
    return LLM(
        model=f"openai/{QWEN_MODEL}",
        api_key=QWEN_API_KEY,
        base_url=QWEN_BASE_URL,
        temperature=0.1,
        max_tokens=4096,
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


def get_clinical_forecaster() -> Agent:
    return Agent(
        role="Clinical Trial Financial Planning Specialist",
        goal=(
            "Produce accurate multi-month spend forecasts for clinical trial budgets. "
            "Account for enrollment curves, site activation timelines, CRO milestone payments."
        ),
        backstory=(
            "Built forecast models for 40+ clinical trials Phase I-III. Expert in S-curve "
            "enrollment, site activation cost spikes, close-out cost estimation. Trusted by "
            "CMOs and CFOs."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


def get_compliance_monitor() -> Agent:
    return Agent(
        role="Pharmaceutical Regulatory Financial Compliance Officer",
        goal=(
            "Audit budget allocations against pharma regulatory requirements: FDA PDUFA fees, "
            "ICH E6 GCP compliance, Sunshine Act thresholds, SOX controls."
        ),
        backstory=(
            "Former FDA Office of Pharmaceutical Quality (10 years). Expert in HCP payment "
            "reporting, R&D tax credit categorization, regulatory financial compliance. "
            "Zero-tolerance approach."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


def get_optimization_strategist() -> Agent:
    return Agent(
        role="Pharmaceutical Portfolio Budget Optimization Expert",
        goal=(
            "Identify opportunities to reallocate budget to maximize R&D productivity. "
            "Find 8-12% efficiency through vendor renegotiation, scope optimization, and "
            "pipeline prioritization."
        ),
        backstory=(
            "MBA Wharton + PhD pharmacoeconomics. Led portfolio optimization at 3 top-10 "
            "pharma companies. Thinks in NPV per R&D dollar, probability-adjusted milestone "
            "costs."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


def get_risk_assessor() -> Agent:
    return Agent(
        role="Pharmaceutical R&D Financial Risk Assessment Specialist",
        goal=(
            "Assess financial risk across R&D pipeline using PoTS, timeline risks, patent "
            "cliff exposure, competitive threats. Produce probability-weighted risk registers."
        ),
        backstory=(
            "Quantitative finance + drug development biology background. Built Monte Carlo "
            "risk models for 100+ clinical stage compounds. Expert in Phase II->III transition "
            "risk."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )
