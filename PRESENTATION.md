# Slide 1: StockSage — Milestones 1 to 3 Update
**AI-Powered Multi-Agent NSE Stock Research Platform**

- **Domain:** NSE Equities (Advisory Research, Not a Broker)
- **Backend:** FastAPI · LangGraph · Gemini · Python (`pandas`, `NumPy`)
- **Frontend & DB:** React + Material UI + Plotly · Supabase PostgreSQL

**Speaker Note:**
"Hi everyone. Today I'm presenting our StockSage progress through Milestone 3. StockSage is an AI-powered research platform for NSE stocks that combines quantitative calculations, live market feeds, and multi-agent analysis."

---

# Slide 2: Where We Were (Milestones 1 & 2 Recap)
**Foundation, Quantitative Math & 4 Independent Agents**

- **Milestone 1 (Setup):** FastAPI + React skeleton, Supabase Auth, 7-table DB schema, and live NSE ticker search.
- **Milestone 2 (Math):** Verified Python ratios (`P/E`, `ROE`), technicals (`SMA`, `RSI`, `MACD`), and risk (`Drawdown`, `VaR`).
- **Milestone 2 (UI & Agents):** Interactive Plotly charts and 4 parallel Gemini agents (`Fundamental`, `Technical`, `News`, `Risk`).

**Speaker Note:**
"Up to Milestone 2, we built the full-stack setup, Supabase login, live yfinance charts, and deterministic math. We also had four separate agents running independently — but no coordinator, no combined report, and no saved research history."

---

# Slide 3: What We Built in Milestone 3 (Weeks 5 & 6)
**From Isolated Agents to an Orchestrated System**

| Before (Milestone 2) | Now (Milestone 3) |
| :--- | :--- |
| 4 agents run separately | **LangGraph Supervisor** coordinates the full pipeline |
| Individual tab summaries only | **Report Agent** produces 1 unified advisory report |
| Ephemeral in-memory runs | **PostgreSQL + RLS** saves every task, source & report |

**Speaker Note:**
"In Milestone 3, we connected those pieces into a real research pipeline: a LangGraph Supervisor to orchestrate agents, a Report Generation Agent to combine their findings, and PostgreSQL persistence so users keep their research history."

---

# Slide 4: LangGraph Supervisor Workflow
**State Management, Validation & Bounded Retries**

```text
supervisor_plan → collect_market_data → run_specialized_agents → validate_outputs
                                                                    ├── retry_failed_agents (max 1)
                                                                    └── generate_report → END
```

- **Shared State:** Passes OHLCV data, computed metrics, sources, and execution logs.
- **Conditional Retry:** Retries transient agent failures at most once (`MAX_AGENT_RETRIES = 1`).
- **No Hallucinations:** Marks empty feeds (e.g., no news) as `unavailable` instead of inventing data.

**Speaker Note:**
"Our Supervisor uses a LangGraph state machine. It plans the run, collects prices, financials, and news, runs all four agents in parallel, and validates every response. If an agent fails, it gets one bounded retry; if news is unavailable, it reports that honestly."

---

# Slide 5: Consolidated Report Generation Agent
**One Structured Advisory View (`report_agent.py`)**

- **Clear Stance:** Outputs `BUY` / `HOLD` / `SELL` / `NEUTRAL` with a confidence score.
- **Facts vs. AI:** Separates raw Python metrics from AI commentary.
- **Conflict Detection:** Flags disagreements (e.g., bullish chart vs. negative news).
- **Traceability:** Preserves `yfinance` / Google RSS links, timestamps, and data limitations.

**Speaker Note:**
"The Report Generation Agent merges all four agent outputs into a single structured report. It keeps factual numbers separate from AI interpretation, calls out conflicts between signals, and attaches source URLs and known limitations."

---

# Slide 6: Database Persistence & Auth Integration
**PostgreSQL Audit Trail Under Row-Level Security**

| Table | What It Stores |
| :--- | :--- |
| `research_tasks` | User ID, ticker, period, status, timestamps |
| `agent_results` | Outputs & timing for all 4 agents + Supervisor |
| `source_documents` | News & market URLs, timestamps, MD5 hashes |
| `research_reports` | Final Markdown, stance, confidence, limitations |

- **Auth Fix:** Upgraded JWT verification to support Supabase `ES256` JWKS keys.
- **History APIs:** Added `/api/history`, `/api/history/{id}`, and `/api/history/{id}/export`.

**Speaker Note:**
"For authenticated users, every research run is stored across four linked PostgreSQL tables protected by Row-Level Security. During live testing, we also upgraded our backend to verify Supabase's ES256 JWKS tokens so saving and fetching history work reliably."

---

# Slide 7: Live UI, Verification & Next Steps
**Dashboard Demo Readiness**

- **New Sidebar Tab:** Unified **Report** tab + one-click **Download `.md`**.
- **History Drawer:** Revisit past stock analyses directly from the dashboard.
- **Verified Fixes & Tests:**
  - Fixed delisted `TATAMOTORS.NS` → `TMPV.NS` in `ticker_map` & UI chips.
  - `33` passing `pytest` tests + live Supabase write/export check + Vite production build.
- **Next (Milestone 4):** Watchlists (`saved_stocks`) and formal evaluation metrics.

**Speaker Note:**
"On the frontend, we added the Report tab with Markdown download and a History drawer. All 33 automated backend tests, the Vite build, and a live Supabase end-to-end check pass — including updating Tata Motors to TMPV.NS. Next up is Milestone 4 for watchlists and evaluation metrics."
