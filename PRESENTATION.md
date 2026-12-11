# Slide 1: StockSage — Milestone 3 Progress Report
## AI-Powered Multi-Agent Stock Research Analyst

- **Project Goal:** AI-assisted equity research platform for NSE stocks (advisory research, not a brokerage)
- **Core Stack:** React + Plotly · FastAPI + LangGraph · Gemini · Supabase PostgreSQL
- **Progress Covered:** Recap of Milestones 1–2 (Weeks 1–4) and completion of Milestone 3 (Weeks 5–6)

---

# Slide 2: Progress So Far — Milestones 1 & 2 (Weeks 1–4)
## Platform Foundation, Financial Math & Independent Agents

- **Milestone 1 (Setup & Data):**
  - Built React frontend, FastAPI backend, and Supabase JWT authentication
  - Designed PostgreSQL database schema and NSE ticker mapping
  - Connected historical OHLCV market data retrieval with missing/duplicate checks
- **Milestone 2 (Analysis & 4 Agents):**
  - Implemented verified Python formulas for financial ratios, technical indicators (`SMA`, `EMA`, `RSI`, `MACD`), and risk (`Volatility`, `Max Drawdown`, `95% VaR`)
  - Built interactive Plotly price & indicator charts plus `yfinance` and Google News RSS integration
  - Created 4 independent AI agents (`Fundamental`, `Technical`, `News & Sentiment`, `Risk`) returning structured insights and dated source links

---

# Slide 3: Why Milestone 3? (Weeks 5 & 6)
## Moving from Isolated Agents to an Orchestrated Research System

| Stage | Before (Milestone 2) | Now (Milestone 3) |
| :--- | :--- | :--- |
| **Coordination** | 4 agents triggered separately | **LangGraph Supervisor** manages the full workflow |
| **Error Recovery** | No retry or validation flow | **Output validation + bounded retries** (max 1 retry) |
| **Final Output** | 4 separate agent tabs only | **Consolidated Report** combining all perspectives |
| **Persistence** | Results lost on refresh | **Saved in PostgreSQL** with full research history |

---

# Slide 4: LangGraph Supervisor Workflow
## State Management, Routing & Failure Handling

```mermaid
flowchart LR
    A[User Stock Query] --> B[Plan & Collect Market Data]
    B --> C[Run 4 Agents in Parallel]
    C --> D[Validate Agent Outputs]
    D -->|Transient Failure| E[Bounded Retry - Max 1]
    E --> D
    D -->|Complete / Fallback| F[Generate Consolidated Report]
    F --> G[Save to PostgreSQL]
```

- **Shared Workflow State:** Passes price history, computed ratios, news items, agent results, and execution logs across steps
- **Fault Tolerance:** Retries failed agent calls within configured limits while treating empty news feeds as `unavailable` instead of inventing articles

---

# Slide 5: Consolidated Report Generation Agent
## Turning Multi-Agent Findings into One Structured Report

| Input Agent | What It Contributes to the Final Report |
| :--- | :--- |
| **Fundamental** | Revenue/profit growth, margins, debt stability, `P/E` & `P/B` valuation |
| **Technical** | Historical trend, `SMA`/`EMA` levels, `RSI-14`, `MACD` momentum signals |
| **News & Sentiment** | Corporate announcements, sentiment classification, source links & dates |
| **Risk** | Drawdown, annualized volatility, `VaR`, and cross-signal uncertainty |

- **Report Structure:** Executive Summary (`BUY` / `HOLD` / `SELL` / `NEUTRAL` + confidence), Financial & Technical Snapshots, Cross-Agent Conflicts, and Data Limitations
- **Factual Integrity:** Clearly separates deterministic Python metrics from AI commentary

---

# Slide 6: PostgreSQL Persistence & Security
## Full Research Audit Trail Stored per User

- **Research Tasks:** Tracks user, requested stock, timeframe (`1mo`–`1y`), workflow status, and completion timestamps
- **Agent Results:** Stores structured JSON output, execution status, and latency (`ms`) for every agent and the Supervisor
- **Source Documents:** Logs external market/news URLs, publication dates, retrieval timestamps, and content hashes
- **Research Reports:** Saves the final Markdown report, executive summary, stance, confidence score, and limitations
- **Access Control:** Protected by Supabase JWT authentication (`ES256` / `HS256`) and PostgreSQL Row-Level Security

---

# Slide 7: Dashboard Demo Flow
## What the User Sees in the Application

1. **Search:** Type any NSE company or ticker with live autocomplete → inspect quick 3-month preview → sign in
2. **Analyze:** Interactive Plotly candlestick chart (`SMA`, `EMA`, `RSI`, `MACD`) alongside ratios, historical financials, and dated news links
3. **Explore Consolidated Report:** Right sidebar now includes a unified **Report** tab + **Download `.md`** button alongside the 4 individual agent tabs and follow-up Q&A
4. **Revisit History:** Top **History** drawer lists previous analyses stored in PostgreSQL and reloads them on click

---

# Slide 8: Milestone 3 Verification & Next Steps
## Evaluation Criteria Check & Milestone 4 Roadmap

- **Milestone 3 Outcomes Verified:**
  - LangGraph Supervisor orchestrates agents with conditional transitions and bounded retries ✅
  - Consolidated report highlights cross-agent conflicts, source metadata, and data limitations ✅
  - Research tasks, agent outputs, sources, and reports persisted in PostgreSQL ✅
  - `33` automated `pytest` tests passing, Vite production build clean, and live DB + search simulation verified (`TATAMOTORS` updated to `TMPV.NS`) ✅
- **Upcoming — Milestone 4 (Weeks 7 & 8):**
  - Saved stocks & watchlist management UI/APIs
  - Formal evaluation metrics (calculation accuracy, citation coverage, response time, and cost per report)
