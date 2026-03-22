"""
httpx-based API client for PharmaBudget AI frontend.
All requests target the FastAPI backend at API_BASE_URL.
"""
import time
import os
from typing import Optional

import httpx
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

# ---------------------------------------------------------------------------
# Core HTTP helpers
# ---------------------------------------------------------------------------

def _handle_response(resp: httpx.Response) -> dict:
    """Raise on HTTP error, otherwise return parsed JSON."""
    resp.raise_for_status()
    return resp.json()


def get(path: str, params: dict = None) -> dict:
    """GET request, returns response dict. Shows st.error on failure."""
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(f"{API_BASE}{path}", params=params)
            return _handle_response(resp)
    except httpx.ConnectError:
        st.error(
            f"无法连接后端服务，请确认服务已启动（{API_BASE}）。"
            "启动命令：`uvicorn backend.main:app --reload`"
        )
        return {}
    except httpx.TimeoutException:
        st.error("请求超时，后端服务可能负载过高，请稍后重试。")
        return {}
    except httpx.HTTPStatusError as e:
        st.error(f"错误 {e.response.status_code}：{e.response.text[:300]}")
        return {}
    except Exception as e:
        st.error(f"错误：{e}")
        return {}


def post(path: str, data: dict) -> dict:
    """POST request, returns response dict."""
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(f"{API_BASE}{path}", json=data)
            return _handle_response(resp)
    except httpx.ConnectError:
        st.error(
            f"无法连接后端服务，请确认服务已启动（{API_BASE}）。"
            "启动命令：`uvicorn backend.main:app --reload`"
        )
        return {}
    except httpx.HTTPStatusError as e:
        st.error(f"错误 {e.response.status_code}：{e.response.text[:300]}")
        return {}
    except Exception as e:
        st.error(f"错误：{e}")
        return {}


def put(path: str, data: dict) -> dict:
    """PUT request, returns response dict."""
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.put(f"{API_BASE}{path}", json=data)
            return _handle_response(resp)
    except httpx.ConnectError:
        st.error(f"无法连接后端服务，请确认服务已启动（{API_BASE}）。")
        return {}
    except httpx.HTTPStatusError as e:
        st.error(f"错误 {e.response.status_code}：{e.response.text[:300]}")
        return {}
    except Exception as e:
        st.error(f"错误：{e}")
        return {}


def delete(path: str) -> dict:
    """DELETE request, returns response dict."""
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.delete(f"{API_BASE}{path}")
            return _handle_response(resp)
    except httpx.ConnectError:
        st.error(f"无法连接后端服务，请确认服务已启动（{API_BASE}）。")
        return {}
    except httpx.HTTPStatusError as e:
        st.error(f"错误 {e.response.status_code}：{e.response.text[:300]}")
        return {}
    except Exception as e:
        st.error(f"错误：{e}")
        return {}


# ---------------------------------------------------------------------------
# Domain-specific helpers
# ---------------------------------------------------------------------------

def seed_db() -> dict:
    """POST /api/seed — load demo data."""
    return post("/api/seed", {})


def get_budget_summary(year_id: int = 1) -> dict:
    """GET /api/budgets/summary — returns BudgetSummary dict."""
    resp = get("/api/budgets/summary", params={"year_id": year_id})
    return resp.get("data", {}) if resp else {}


def get_departments() -> list:
    """GET /api/departments/ — returns list of department dicts."""
    resp = get("/api/departments/")
    return resp.get("data", []) if resp else []


def get_projects(filters: dict = None) -> list:
    """GET /api/projects/ — returns list of project dicts."""
    resp = get("/api/projects/", params=filters)
    return resp.get("data", []) if resp else []


def get_transactions(filters: dict = None) -> list:
    """GET /api/transactions/ — returns list of transaction dicts."""
    resp = get("/api/transactions/", params=filters)
    return resp.get("data", []) if resp else []


def get_budgets(filters: dict = None) -> list:
    """GET /api/budgets/ — returns list of budget dicts."""
    resp = get("/api/budgets/", params=filters)
    return resp.get("data", []) if resp else []


def get_ai_results(analysis_type: str = None) -> list:
    """GET /api/ai/results — returns list of AI analysis result dicts."""
    params = {}
    if analysis_type:
        params["analysis_type"] = analysis_type
    resp = get("/api/ai/results", params=params if params else None)
    return resp.get("data", []) if resp else []


def get_alerts() -> list:
    """GET /api/ai/alerts — returns list of budget alert dicts."""
    resp = get("/api/ai/alerts")
    return resp.get("data", []) if resp else []


def trigger_analysis(analysis_type: str, payload: dict) -> dict:
    """POST /api/ai/analyze/{analysis_type} — returns {result_id, status}."""
    resp = post(f"/api/ai/analyze/{analysis_type}", payload)
    return resp.get("data", {}) if resp else {}


def poll_result(result_id: int, max_wait: int = 120) -> dict:
    """Poll GET /api/ai/results/{result_id} every 2s until status != 'processing'.

    Returns the result dict (with result_json already parsed on the backend)
    or an error dict if the timeout is reached.
    """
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
            pass
        time.sleep(2)
    return {"status": "请求超时", "error": f"分析未在 {max_wait} 秒内完成"}


def get_project_spend(project_id: int) -> list:
    """GET /api/projects/{project_id}/spend — returns category spend list."""
    resp = get(f"/api/projects/{project_id}/spend")
    return resp.get("data", []) if resp else []


def get_variance_report(year_id: int = None, dept_id: int = None) -> list:
    """GET /api/budgets/variance — returns variance report list."""
    params = {}
    if year_id:
        params["year_id"] = year_id
    if dept_id:
        params["dept_id"] = dept_id
    resp = get("/api/budgets/variance", params=params if params else None)
    return resp.get("data", []) if resp else []


def create_budget(payload: dict) -> dict:
    """POST /api/budgets/ — create a new budget line."""
    resp = post("/api/budgets/", payload)
    return resp.get("data", {}) if resp else {}


def create_transaction(payload: dict) -> dict:
    """POST /api/transactions/ — create a new transaction."""
    resp = post("/api/transactions/", payload)
    return resp.get("data", {}) if resp else {}


def delete_transaction(txn_id: int) -> dict:
    """DELETE /api/transactions/{txn_id}."""
    resp = delete(f"/api/transactions/{txn_id}")
    return resp.get("data", {}) if resp else {}


def create_project(payload: dict) -> dict:
    """POST /api/projects/ — create a new project."""
    resp = post("/api/projects/", payload)
    return resp.get("data", {}) if resp else {}


def health_check() -> bool:
    """Return True if backend is reachable."""
    try:
        with httpx.Client(timeout=5.0) as client:
            resp = client.get(f"{API_BASE}/health")
            return resp.status_code < 500
    except Exception:
        return False
