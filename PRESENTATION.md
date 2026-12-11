# Slide 1: StockSage — Milestone 3 Progress Report
## Multi-Agent NSE Stock Research Analyst

- **Scope:** Full-stack AI stock research platform for NSE equities (`1mo` / `3mo` / `6mo` / `1y` windows)
- **Architecture:** React + MUI + Plotly frontend · FastAPI + LangGraph backend · Supabase PostgreSQL & Auth
- **Current Stage:** Milestones 1, 2, and 3 complete (Weeks 1–6)

---

# Slide 2: Recap — Milestones 1 & 2 (Weeks 1–4)
## Architecture, Data Pipeline, Quantitative Math & Individual Agents

- **Backend & Database Setup:** FastAPI + React skeleton, Supabase Auth, and 7-table PostgreSQL schema (`profiles`, `ticker_map`, `research_tasks`, `agent_results`, `source_documents`, `research_reports`, `saved_stocks`) with Row-Level Security
- **Market Data & Validation:** `ticker_map` search (60+ NSE stocks), `yfinance` OHLCV retrieval with warm-up lookback, and duplicate/null/sanity validation
- **Deterministic Quant Engine (`pandas` / `NumPy`):**
  - *Technical:* `SMA-20`, `SMA-50`, `EMA-20`, `RSI-14`, `MACD (12, 26, 9)`, annualized volatility
  - *Fundamental:* `P/E`, `P/B`, `ROE`, margins, `Debt/Equity`, `Current Ratio`, YoY revenue/earnings growth
  - *Risk:* Peak-to-trough `Max Drawdown`, `95% Daily VaR`, Sharpe ratio proxy
- **4 Specialized Gemini Agents + UI:** `Fundamental`, `Technical`, `News & Sentiment` (`yfinance` + Google News RSS), and `Risk` agents with interactive Plotly charts and domain-isolated follow-up chat

---

# Slide 3: Milestone 3 Objective (Weeks 5 & 6)
## Supervisor Orchestration, Report Synthesis & History Persistence

| Aspect | Milestone 2 Baseline | Milestone 3 Upgrade |
| :--- | :--- | :--- |
| **Execution** | Direct 4-thread API call | **LangGraph `StateGraph`** supervisor workflow |
| **Resilience** | Single attempt per endpoint | Output validation + **bounded retry (`MAX = 1`)** |
| **Synthesis** | 4 separate agent tabs only | **Consolidated Report Agent** + `.md` export |
| **Storage** | Stateless per request | Full **PostgreSQL persistence** & History APIs |

---

# Slide 4: LangGraph Supervisor Architecture
## State Management, Conditional Routing & Fault Handling (`supervisor.py`)

```text
START → supervisor_plan → collect_market_data → run_specialized_agents → validate_outputs
                                                                              ├── retry_failed_agents (max 1 retry)
                                                                              └── generate_report → END
```

- **Shared Workflow State (`ResearchWorkflowState`):** Carries market data, deterministic metrics, 4 agent outputs, `source_documents`, retry counters, and per-node timestamps (`execution_log`)
- **Validation & Bounded Retries:** Verifies `status == "success"` and non-empty report content; routes transient agent failures through `retry_failed_agents` at most once
- **Honest Gap Handling:** Empty news feeds stay marked `unavailable` rather than retrying or fabricating headlines

---

# Slide 5: Consolidated Report Generation Agent
## Cross-Agent Synthesis & Auditability (`report_agent.py`)

- **Structured Output (`ConsolidatedReportOutput`):** Produces `BUY` / `HOLD` / `SELL` / `NEUTRAL` advisory stance, `confidence_score`, `conflicting_findings`, `limitations`, and formatted Markdown
- **Required Report Sections:**
  - *Executive Summary* & *Company / Valuation Snapshot*
  - *Technical & Trend Signals* vs. *News & Corporate Catalysts*
  - *Risk & Conflicting Findings* (flags disagreements across price trend, fundamentals, and news)
  - *Limitations & Disclaimer* (lists missing financial fields and any fallback/unavailable feeds)
- **LLM + Fallback:** Powered by `gemini-3.5-flash-lite` (`gemini-3.1-flash-lite` fallback) with deterministic heuristic synthesis when offline

---

# Slide 6: PostgreSQL Persistence & Auth Integration
## Audit Trail Under Supabase Row-Level Security

| Table | Persisted Data |
| :--- | :--- |
| `research_tasks` | `user_id`, ticker, `yfinance_symbol`, period, status (`running` → `completed`), timestamps |
| `agent_results` | JSON outputs, mapped status, errors, and latency (`ms`) for 4 agents + Supervisor |
| `source_documents` | `yfinance` & Google News RSS URLs, titles, normalized `published_at`, MD5 `content_hash` |
| `research_reports` | Final Markdown, executive summary, stance, confidence score, limitations |

- **ES256 Auth Fix (`auth.py`):** Added Supabase JWKS (`ES256` / `RS256`) verification alongside `HS256`, plus automatic session refresh (`getActiveAccessToken`) on the frontend
- **History & Export Endpoints (`history.py`):** `GET /api/history`, `GET /api/history/{task_id}`, and `GET /api/history/{task_id}/export` (`text/markdown` attachment)

---

# Slide 7: UI Updates, Verification & Next Steps
## Live Dashboard Features & Milestone 3 Validation

- **Dashboard UI Enhancements:**
  - Added unified **Report** tab (`AgentChatSidebar.jsx`) with one-click **Download `.md`** alongside `Fundamental`, `Technical`, `News`, and `Risk` tabs
  - Added **History** drawer (`DashboardPage.jsx`) to reload saved analyses from PostgreSQL
- **Bug Fixes & Live Verification:**
  - Fixed delisted `TATAMOTORS.NS` → `TMPV.NS` in `ticker_map` migration and UI chips
  - `33` automated `pytest` tests passing (quant math, validation, LangGraph workflow & retries, report conflicts, `ES256` auth, DB persistence, history export)
  - Live end-to-end check verified authenticated persistence (`persisted: true`), history retrieval, and Vite production build
- **Next (Milestone 4 — Weeks 7–8):** Watchlists (`saved_stocks` endpoints & UI) and formal evaluation metrics (calculation accuracy, citation coverage, latency & cost benchmarks)
