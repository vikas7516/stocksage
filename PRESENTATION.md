# Slide 1: StockSage Progress Recap (Milestones 1 & 2)
## What We Had Built Up to Week 4
- **Milestone 1 (Setup, Search & Auth):**
  - FastAPI backend, React + Material UI frontend, and 7-table PostgreSQL schema on Supabase with Row-Level Security.
  - NSE ticker search backed by `ticker_map`, Supabase Auth login flow, and 3-month `yfinance` market data validation.
- **Milestone 2 (Math & 4 Independent Agents):**
  - Deterministic Python calculations (`pandas` & `numpy`) for valuation/financial ratios, technical indicators (`SMA`, `EMA`, `RSI`, `MACD`), and quantitative risk (`Max Drawdown`, `95% VaR`, `Volatility`).
  - Interactive Plotly charts + 4 independent Gemini agents (`Fundamental`, `Technical`, `News & Sentiment` via `yfinance` + Google News RSS, and `Risk`) with structured JSON/Markdown outputs.

> **Speaker Script (Read Aloud):**
> "Before showing Milestone 3, here is a quick recap of what we already built in Milestones 1 and 2. First, we set up our FastAPI backend, React frontend, Supabase authentication, and the 7-table PostgreSQL database with NSE ticker search. Next, in Milestone 2, we built deterministic Python math for financial ratios, technical indicators like SMA, RSI, and MACD, and risk metrics like drawdown and VaR, along with interactive Plotly charts and four independent research agents — Fundamental, Technical, News, and Risk. Up to Week 4, those four agents ran individually without an overarching coordinator, a single combined report, or saving research runs to the database."

---

# Slide 2: Milestone 3 — LangGraph Supervisor Architecture (Weeks 5 & 6)
## Coordinating the Workflow with State & Bounded Retries
- **Supervisor (`supervisor.py`):** Replaced standalone parallel execution with a compiled `LangGraph` `StateGraph` (`supervisor_plan` → `collect_market_data` → `run_specialized_agents` → `validate_outputs` → conditional retry → `generate_report`).
- **Shared Workflow State:** Tracks market data, deterministic metrics, agent outputs, retry counters, source metadata, and step timestamps.
- **Conditional Routing & Error Handling:** Checks every agent's output quality and retries failed steps at most once (`MAX_AGENT_RETRIES = 1`); unavailable feeds (such as empty news) are flagged honestly without inventing data.

> **Speaker Script (Read Aloud):**
> "In Milestone 3, our main goal was orchestration, final report synthesis, and database persistence. First, we implemented a Supervisor Agent using LangGraph. Instead of running endpoints loosely, all research now moves through a structured state graph. The supervisor plans the run, collects verified OHLCV data, fundamentals, risk metrics, and news, dispatches all four specialized agents, and then runs a validation node. If an agent fails due to a temporary API error, a conditional edge routes it through a bounded retry — at most once — before moving to final report generation. If a feed like news has no articles, it marks that feed unavailable rather than hallucinating."

---

# Slide 3: Consolidated Report Agent & PostgreSQL Persistence
## Combined Advisory Report + Full Audit Trail
- **Report Generation Agent (`report_agent.py`):** Synthesizes all 4 agent perspectives into one structured Markdown report with an Executive Summary (`BUY` / `HOLD` / `SELL` / `NEUTRAL` + confidence), Valuation vs. Technicals, Cross-Agent Conflicts, and Data Limitations.
- **Factual Separation & Citations:** Distinguishes computed Python metrics from AI commentary and preserves source URLs, timestamps, and MD5 content hashes.
- **Database Persistence (`persistence.py` + Supabase RLS):** Saves every authenticated run across `research_tasks`, `agent_results`, `source_documents`, and `research_reports`, with `ES256` JWKS verification in `auth.py`.

> **Speaker Script (Read Aloud):**
> "Next, we built the Report Generation Agent. It takes all four specialist reports plus the raw calculated numbers and combines them into a single clean Markdown report. It explicitly highlights where agents disagree — for example, strong fundamentals alongside negative news or high volatility — and lists missing data or short-window limitations. On the backend, every research run for a signed-in user is now stored in PostgreSQL under Row-Level Security across four linked tables: research tasks, individual agent results, grounding source documents with timestamps, and the final consolidated report. During testing, we also updated our backend JWT verification to support Supabase's ES256 JWKS signing keys so authenticated persistence works end-to-end."

---

# Slide 4: Updated Dashboard Demo & Milestone 3 Verification
## Live UI Features & Verification Results
- **Updated Right Sidebar (`Report` Tab):** Added a unified **Report** tab alongside **Fundamental**, **Technical**, **News**, and **Risk**, complete with follow-up Q&A and **Download `.md`** export.
- **Research History (`history.py` + History Drawer):** Added `/api/history`, `/api/history/{task_id}`, and `/api/history/{task_id}/export`, plus a **History** drawer on the dashboard to revisit past stock reports.
- **Verified Outcomes:**
  - `33 passed` automated `pytest` tests (math, validation, LangGraph workflow & retries, report conflicts, ES256 auth, persistence, history export).
  - Live end-to-end simulation confirmed Supabase persistence, `.md` export, and updated `TATAMOTORS` → `TMPV.NS` ticker mapping.
  - Production React frontend built cleanly and deployed.

> **Speaker Script (Read Aloud):**
> "To show this on the UI, we kept the four individual agent tabs in the dashboard sidebar and added a dedicated Report tab right alongside them, along with a one-click Markdown download button and a History drawer to reload saved runs from the database. Before wrapping up Milestone 3, we ran both automated unit tests — 33 passing tests covering LangGraph routing, bounded retries, conflict detection, and database persistence — and a live end-to-end simulation against Supabase and market data feeds. That simulation also caught and fixed two real-world issues: Supabase's ES256 token verification and Tata Motors' ticker update to TMPV.NS. With this, all Milestone 1 through Milestone 3 deliverables are complete, leaving Watchlists and final evaluation metrics for Milestone 4."
