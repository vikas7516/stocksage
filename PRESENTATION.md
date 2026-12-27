# Slide 1: StockSage — Final Evaluation & Live Demo
## Final Milestone: Dashboard Workspace, Evaluation & Deployment

- **Platform:** StockSage — AI-powered NSE stock research platform (advisory research, not a brokerage)
- **Final Milestone Focus:** Watchlist workspace, comprehensive 5-report PDF export, evaluation benchmarks, password-protected Admin console, and CI/CD deployment
- **Live URL:** https://stocksage-frontend-0wht.onrender.com/

---

# Slide 2: Complete Research Dashboard & Watchlist Workspace
## Progressive Loading, Saved Stocks & Preferences

- **Progressive Two-Phase Loading:** Reuses search preview data (`0ms` chart render) and loads ratios, risk metrics, and news first while the multi-agent sidebar synthesizes insights in the background
- **Watchlist Management (`saved_stocks`):** One-click **Save / Saved** toggle backed by user-scoped PostgreSQL Row-Level Security (`/api/watchlist`), alongside the **History | Watchlist** drawer
- **Persistent User Preferences:** Saves preferred analysis timeframe (`1mo` / `3mo` / `6mo` / `1y`) across sessions

---

# Slide 3: Comprehensive Stock Research PDF Export
## All 5 Reports, Interactive Chart & Quantitative Statistics

- **One-Click Executive PDF (`Download Full PDF`):** Generated cleanly in-browser with `jsPDF`, `autoTable`, and `Plotly.toImage`
- **Included Sections:**
  - Header banner with **Advisory Stance Badge** (`BUY` / `HOLD` / `SELL` / `NEUTRAL`) & Confidence %
  - Key Statistics Snapshot & embedded high-resolution **Price + Indicator Chart PNG**
  - Formatted **Fundamental, Technical, Risk, and Historical Financial Statistics** tables
  - **All 5 Reports:** Consolidated Advisor Report + Fundamental + Technical + News & Sentiment + Risk
  - Grounding News & Supporting Sources table with clickable **Open Article** hyperlinks

---

# Slide 4: Admin Telemetry Console & Evaluation Benchmarks
## Measured Quality, Reliability & Cost Metrics (`EVALUATION.md`)

- **Password-Secured Admin Console (`/admin`):** Protected by a bcrypt password hash stored in PostgreSQL (`admin_settings` + `verify_admin_password` RPC) issuing an HS256 session token
- **Measured Evaluation Metrics:**
  - **Calculation Accuracy:** **100.0%** (8 / 8 formula reference checks verified)
  - **Citation Coverage:** **6–10 verified sources / run** (`100%` URL-grounded)
  - **Agent Completion & Error Recovery:** **100.0%** completion; bounded retry (`MAX = 1`) recovers transient failures
  - **Report Completeness:** **100.0%** (all 5 required sections verified)
  - **Latency & Cost Telemetry:** Tracked per run via Gemini `usageMetadata` (`$0.075/1M` input, `$0.30/1M` output Flash-Lite pricing)

---

# Slide 5: CI/CD, Limitations & Live Demo Flow
## Production Readiness & Walkthrough

- **Automation & Deployment:** GitHub Actions CI runs `38` `pytest` tests and the Vite production build on every push to `main`; deployed across Render + Supabase PostgreSQL
- **Key Limitations & Future Scope:** Shared cloud IP throttling on Yahoo `quoteSummary` (mitigated via Screener.in fallback); future extensions include scheduled watchlist alerts, direct NSE/BSE filings, and peer comparisons
- **Live Demo Flow:** Search stock → instant chart & ratios → review **Report** & 4 agent tabs → **Download Full PDF** → save to **Watchlist** & inspect **History** → unlock `/admin` evaluation console
