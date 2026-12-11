# Slide 1: Milestone 3 Overview (Weeks 5 & 6)
## StockSage — LangGraph Supervisor & Consolidated Report Generation
- **Goal:** Orchestrate all 4 specialized research agents via a Supervisor workflow, consolidate findings into one structured report, and store research history in PostgreSQL/Supabase.
- **Orchestration:** LangGraph `StateGraph` (`supervisor_plan` → `collect_market_data` → `run_specialized_agents` → `validate_outputs` → conditional bounded retry → `generate_report`).
- **Auth & Persistence:** Supabase JWT verification forwards user context into PostgreSQL (`research_tasks`, `agent_results`, `source_documents`, `research_reports`) under Row-Level Security.

---

# Slide 2: LangGraph Supervisor Architecture
- **Shared Workflow State (`ResearchWorkflowState`):** Passes market data, metrics, agent outputs, retry counters, source metadata, and execution logs across graph nodes.
- **Conditional Routing & Bounded Retries:** Validates agent outputs (`status`, non-empty content) and retries transient failures at most once (`MAX_AGENT_RETRIES = 1`) before continuing safely.
- **Conflict & Gap Handling:** Tracks unavailable feeds (e.g., empty news) honestly without inventing data.

---

# Slide 3: Report Generation Agent & Storage
- **Consolidated Report (`report_agent.py`):** Synthesizes Fundamental, Technical, News, and Risk views into structured sections:
  - Executive Summary (`BUY` / `HOLD` / `SELL` / `NEUTRAL` + confidence score)
  - Company & Valuation Snapshot vs. Technical Signals
  - Risk, Conflicting Findings & Data Limitations
- **Auditability:** Separates deterministic metrics from AI commentary and links `yfinance` / Google News RSS URLs with timestamps and content hashes.
- **History & Export (`history.py`):** Authenticated users can list past runs (`/api/history`) and download `.md` reports.

---

# Slide 4: Dashboard Demo & Milestone 3 Verification
- **Updated Sidebar:** Added **Report** tab (consolidated view + `Download .md`) alongside **Fundamental**, **Technical**, **News**, and **Risk** tabs, plus a **History** drawer.
- **Verified Outcomes:**
  - LangGraph Supervisor workflow with conditional state transitions & bounded retries ✅
  - Consolidated Report distinguishing facts, interpretations, conflicts & limitations ✅
  - Supabase RLS policies pushed and research runs persisted ✅
  - 32 automated `pytest` tests passing and production React build verified ✅
