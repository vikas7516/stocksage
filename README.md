# StockSage

AI-powered NSE equity research and advisory platform built with React, FastAPI, LangGraph, Gemini, and Supabase PostgreSQL.

**Live App:** https://stocksage-frontend-0wht.onrender.com/

## Architecture & Structure

- `frontend/` — React + Vite + Material UI + Plotly dashboard, autocomplete stock search, Watchlist & History workspace, password-protected Admin console, and comprehensive PDF report export.
- `backend/` — FastAPI REST API, deterministic quantitative engine (`pandas`, `NumPy`), LangGraph Supervisor & 5 specialized agents, telemetry tracker, and automated `pytest` suite.
- `supabase/migrations/` — PostgreSQL schema, `ticker_map` seed data, Row-Level Security policies, and `pgcrypto` admin authentication RPC.
- `.github/workflows/` — GitHub Actions CI running backend tests and frontend production builds.

## Core Capabilities

- **Search & Live Market Data:** Autocomplete over NSE tickers with OHLCV validation and multi-source fallback (`yfinance` + Screener.in).
- **Deterministic Quantitative Engine:** Computes `SMA-20/50`, `EMA-20`, `RSI-14`, `MACD`, `P/E`, `P/B`, `ROE`, margins, `Debt/Equity`, `Max Drawdown`, `95% Daily VaR`, and Sharpe ratio proxy.
- **LangGraph Multi-Agent Research:** Parallel execution of Fundamental, Technical, News & Sentiment (`yfinance` + Google News RSS), and Risk agents, supervised with bounded retries and consolidated into a single citation-backed advisory report.
- **Persistence & Export:** Supabase Auth (`ES256` JWKS / `HS256`), saved research history, user watchlists (`saved_stocks`), and one-click multi-page PDF export (chart + statistics + all 5 agent reports).

## Local Development

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Verification

```bash
cd backend && pytest -v tests/
cd frontend && npm run build
```
