# Slide 1: Final Milestone Objectives
## Dashboard, Evaluation, and Deployment (Weeks 7 & 8)

- Build the React research dashboard and integrate stock search and report-generation APIs.
- Display price charts, financial metrics, news, and risk findings.
- Implement saved stocks (watchlist), research history, and PDF or Markdown report export.
- Test API reliability and failure recovery.
- Evaluate calculation accuracy, citation quality, response time, and cost per research task.
- Deploy the frontend, backend, and PostgreSQL database with environment variables, HTTPS, and CORS.
- Document testing results, project limitations, and future enhancements.

---

# Slide 2: Research Dashboard & Integration
## What We Built

- Built the React dashboard connected to the stock search, live market snapshot, and multi-agent report APIs.
- Displays interactive price charts (`SMA`, `EMA`, `RSI`, `MACD`), financial ratios, multi-year revenue and profit records, risk metrics, and dated news links.
- Shows the consolidated final report alongside separate Fundamental, Technical, News, and Risk tabs with follow-up Q&A.
- Added progressive loading so charts and metrics appear immediately while agent reports finish generating.

---

# Slide 3: Saved Stocks, Research History & PDF Export
## What We Built

- Implemented Saved Stocks (Watchlist) backed by PostgreSQL; users can bookmark stocks and switch between them directly from the dashboard header.
- Connected per-user Research History storing completed tasks, agent outputs, source links, and final reports.
- Added a header **Download PDF** button generating a full report containing the price chart, financial and risk tables, clickable news sources, and all five agent reports.
- Added a **Log out** button and a password-protected Admin page listing users, their saved stocks, research activity, and overall metrics.

---

# Slide 4: Testing & Evaluation Results
## What We Verified

- **Calculation Accuracy:** All `8 / 8` benchmark checks passed against independent reference calculations.
- **Citation Coverage & Quality:** Live runs (`INFY`, `RELIANCE`, `HDFCBANK`) recorded `6` to `10` verified source links per report with titles and dates; report completeness scored `100%` (`5 / 5` sections).
- **Reliability & Failure Recovery:** Verified automatic retry on injected agent failure (`MAX = 1` retry) and all `39` automated tests pass.
- **Response Time & Cost:** Live Render `INFY` run completed in `16.5s` with all four agents and the consolidated report succeeding at an estimated cost of `$0.0035` per report.

---

# Slide 5: Deployment, Limitations & Future Enhancements
## What We Configured & Documented

- **Deployment & Security:** Frontend and backend deployed on Render; PostgreSQL and authentication hosted on Supabase with secrets in environment variables, HTTPS, CORS, row-level database access, and GitHub Actions CI.
- **Limitations:** Shared cloud servers can face external data rate limits (handled with fallback data sources); the default 3-month view shows short-to-medium trends; coverage is focused on NSE-listed stocks.
- **Future Enhancements:** Scheduled watchlist alerts, direct official exchange filings, persistent cost history, and side-by-side peer comparisons.
