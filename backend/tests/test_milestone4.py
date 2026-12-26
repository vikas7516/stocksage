"""Milestone 4 tests: Watchlist CRUD, DB-password Admin console, telemetry, and evaluation checks."""

from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.routers.auth import verify_jwt
from app.services.telemetry import compute_report_completeness, estimate_cost_usd, get_telemetry_summary, record_workflow_run

client = TestClient(app)


def test_watchlist_routes_require_auth_and_crud_flow():
    assert client.get("/api/watchlist").status_code in (401, 403)
    assert client.post("/api/watchlist", json={"ticker_symbol": "INFY"}).status_code in (401, 403)

    app.dependency_overrides[verify_jwt] = lambda: {"sub": "user-7", "email": "user@example.com", "_raw_token": "tok"}
    try:
        with (
            patch("app.routers.watchlist.list_saved_stocks", return_value=[{"ticker_symbol": "INFY", "company_name": "Infosys Limited"}]),
            patch("app.routers.watchlist.add_saved_stock", return_value={"id": "wl-1", "ticker_symbol": "INFY", "company_name": "Infosys Limited"}),
            patch("app.routers.watchlist.remove_saved_stock", return_value=True),
        ):
            r_list = client.get("/api/watchlist")
            assert r_list.status_code == 200
            assert r_list.json()["items"][0]["ticker_symbol"] == "INFY"

            r_add = client.post("/api/watchlist", json={"ticker_symbol": "INFY"})
            assert r_add.status_code == 201
            assert r_add.json()["item"]["ticker_symbol"] == "INFY"

            r_del = client.delete("/api/watchlist/INFY")
            assert r_del.status_code == 200
            assert r_del.json()["removed"] == "INFY"
    finally:
        app.dependency_overrides.pop(verify_jwt, None)


def test_admin_password_login_and_overview_access_control():
    assert client.get("/api/admin/overview").status_code in (401, 403)

    with patch("app.routers.admin._verify_password_in_db", return_value=False):
        r_bad = client.post("/api/admin/login", json={"password": "wrong-password"})
        assert r_bad.status_code == 401

    with (
        patch("app.routers.admin._verify_password_in_db", return_value=True),
        patch("app.routers.admin.fetch_admin_task_snapshot", return_value=[]),
    ):
        r_ok = client.post("/api/admin/login", json={"password": "stocksage-admin"})
        assert r_ok.status_code == 200
        admin_tok = r_ok.json()["admin_token"]

        r_over = client.get("/api/admin/overview", headers={"Authorization": f"Bearer {admin_tok}"})
        assert r_over.status_code == 200
        assert "telemetry" in r_over.json()


def test_telemetry_and_report_completeness():
    md = "\n".join([
        "### Advisory Verdict & Thesis",
        "- **Stance:** BUY",
        "### Factual Baseline vs. AI Interpretation",
        "- Price 1200",
        "### Cross-Agent Conflicts & Watchpoints",
        "- Watch SMA-20",
        "### Key Catalysts & Supporting Sources",
        "- [Deal](https://example.com)",
        "### Data Limitations",
        "- 3mo window",
    ])
    comp = compute_report_completeness(md)
    assert comp["score_pct"] == 100.0
    assert estimate_cost_usd(10000, 2000) > 0

    record_workflow_run(
        symbol="INFY",
        period="3mo",
        total_ms=1450,
        agent_outputs={
            "fundamental": {"status": "success"},
            "technical": {"status": "success"},
            "news": {"status": "success"},
            "risk": {"status": "success"},
        },
        report={"status": "success", "recommendation": "BUY", "report_markdown": md},
        retries={"fundamental": 0},
        source_count=8,
        token_usage={"input_tokens": 5000, "output_tokens": 1200, "total_tokens": 6200},
    )
    summary = get_telemetry_summary()
    assert summary["total_runs"] >= 1
    assert summary["avg_report_completeness_pct"] > 0
