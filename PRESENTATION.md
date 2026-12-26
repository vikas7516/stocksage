# Slide 1: StockSage — Final Project Presentation (Milestones 1–4)
## AI-Powered Multi-Agent Stock Research Analyst

- **Purpose:** Agentic equity research platform for NSE stocks (advisory analysis & reports, not a brokerage)
- **Architecture:** React + Material UI + Plotly · FastAPI + LangGraph · Gemini · Supabase PostgreSQL & Auth
- **Milestones Completed:** Requirements & Setup (M1), Quant Tools & 4 Agents (M2), LangGraph Supervisor & Reports (M3), Watchlist, Evaluation, Admin & CI/CD (M4)

---

# Slide 2: Milestones 1 & 2 — Foundation & Quantitative Engine
## Data Pipeline, Financial Math & Independent Agents

- **Foundation (M1):** React + FastAPI setup, Supabase JWT Auth (`ES256` JWKS + `HS256`), 7-table PostgreSQL schema with Row-Level Security, and `ticker_map` NSE autocomplete search
- **Deterministic Quant Math (M2):**
  - *Technical:* `SMA-20/50`, `EMA-20`, `RSI-14`, `MACD (12,26,9)`, annualized volatility
  - *Fundamental:* `P/E`, `P/B`, `ROE`, margins, `Debt/Equity`, `Current Ratio`, multi-year financials + Screener.in cloud fallback
  - *Risk:* `Max Drawdown`, `95% Daily VaR`, Sharpe ratio proxy
- **4 Specialized Agents (M2):** Fundamental, Technical, News & Sentiment (`yfinance` + Google News RSS), and Risk agents with Plotly charts

---

# Slide 3: Milestone 3 — LangGraph Supervisor & Report Synthesis
## Orchestration, Fault Tolerance & Database Persistence

```mermaid
flowchart LR
    A[User Stock Query] --> B[Plan & Collect Market Data]
    B --> C[Run 4 Agents in Parallel]
    C --> D[Validate Outputs]
    D -->|Transient Error| E[Bounded Retry - Max 1]
    E --> D
    D -->|Complete / Fallback| F[Report Generation Agent]
    F --> G[Save to PostgreSQL + RLS]
```

- **Report Generation Agent:** Synthesizes all 4 agent insights into one structured verdict (`BUY` / `HOLD` / `SELL` / `NEUTRAL`), separating verified metrics from AI interpretation, conflicts, watchpoints, source links, and limitations
- **Persistence & Progressive UI:** Saves tasks, agent outputs, citations, and reports to Supabase; progressive loading shows charts first while agents run

---

# Slide 4: Milestone 4 — Watchlist, Comprehensive PDF & Admin Console
## Complete User Workspace & Operational Governance

- **Saved Stocks / Watchlist:** User-scoped `saved_stocks` API (`/api/watchlist`) + **Save** toggle and **History | Watchlist** workspace drawer
- **Comprehensive Research PDF Export:** One-click PDF generator (`jsPDF` + `Plotly.toImage`) combining:
  - Executive KPI snapshot & embedded interactive price/indicator chart image
  - All **5 Reports** (Consolidated Advisor + Fundamental + Technical + News + Risk)
  - Full raw fundamental, technical, risk, historical financials, and cited news tables
- **Admin & Telemetry Route (`/api/admin/login`, `/api/admin/overview`, `/admin`):** Password-protected console verified against a bcrypt hash stored in PostgreSQL (`admin_settings` + `verify_admin_password`), tracking response times, completion rates, token usage, and cost per report

---

# Slide 5: Evaluation Results & Testing
## Quantitative Verification Across Live & Automated Runs

| Evaluation Metric | Measured Result |
| :--- | :--- |
| **Calculation Accuracy** | **100.0%** (8 / 8 formula reference checks verified) |
| **Citation Coverage & URLs** | **6–10 sources / run** (`100%` grounded in retrieved feeds) |
| **Agent Completion Rate** | **100.0%** across tested NSE tickers (`INFY`, `RELIANCE`, `HDFCBANK`) |
| **Error Recovery** | **Pass** — bounded retry (`MAX = 1`) recovers injected agent failure |
| **Report Completeness** | **100.0%** (all 5 required sections verified) |
| **Response Time** | `5.3s–14.3s` typical (charts render in `0s–2s` via preview reuse + snapshot) |

- **Automation:** Backend `pytest` suite + Frontend Vite production build run cleanly in **GitHub Actions CI** on every push to `main`

---

# Slide 6: Limitations & Future Scope
## Honest Constraints & Next Engineering Steps

- **Current Limitations:**
  - Shared cloud IPs may hit Yahoo `quoteSummary` rate limits (mitigated via Screener.in fallback)
  - Default `3mo` window captures short/medium trends rather than multi-year cycles
  - Focused on NSE equities and English news feeds
- **Future Enhancements:**
  - Scheduled watchlist threshold alerts and breaking-news notifications
  - Direct NSE/BSE quarterly filing ingestion and peer multi-stock comparison views
  - Persistent token-cost ledger across deployments
