# Slide 1: StockSage — Final Milestone Overview
## AI-Powered Stock Research Analyst

- **Project Objective:** A full-stack web application that analyzes NSE-listed stocks using specialized AI agents and generates a consolidated research report.
- **Final Milestone Scope:** Research dashboard integration, saved stocks and history, report export, system evaluation, and cloud deployment.
- **Live Application:** https://stocksage-frontend-0wht.onrender.com/

---

# Slide 2: Interactive Research Dashboard
## Connecting Search, Charts, Metrics, and Agent Reports

- **Stock Search & Market Data:** Users search NSE companies by name or ticker symbol and view validated historical price data.
- **Charts & Quantitative Metrics:** Displays interactive candlestick/line charts (`SMA`, `EMA`, `RSI`, `MACD`), valuation and profitability ratios, multi-year financial history, and risk metrics.
- **News & Citations:** Shows recent company news articles with publisher names, publication dates, sentiment tags, and source links.
- **Multi-Agent View:** Displays the consolidated advisory report alongside individual Fundamental, Technical, News, and Risk agent views with follow-up Q&A.

---

# Slide 3: Saved Stocks, Research History & PDF Export
## User Workspace Features

- **Saved Stocks (Watchlist):** Authenticated users can bookmark stocks and access them quickly from the Watchlist panel.
- **Research History:** Completed research tasks, agent outputs, source links, and final reports are stored in PostgreSQL per user so past reports can be revisited.
- **Comprehensive PDF Export:** Users can download a complete PDF report containing the stock chart, financial and risk tables, news sources, and all five agent reports.

---

# Slide 4: System Testing & Evaluation Results
## Accuracy, Citations, Reliability, and Performance

- **Calculation Accuracy:** Verified financial, technical, and risk formulas against independent reference calculations (`8 / 8` benchmark checks passed).
- **Citation Coverage & Quality:** Analyzed stocks (`INFY`, `RELIANCE`, `HDFCBANK`) recorded `6` to `10` verified source links per run with titles and publication dates.
- **Reliability & Failure Recovery:** Verified bounded retries on agent failure and deterministic fallback outputs when an external service is unavailable (`38` automated tests pass).
- **Response Time & Cost:** Measured end-to-end analysis times (`5.3s`–`14.3s` typical); fallback runs incur zero model cost, and live model token usage and estimated cost are tracked per task.

---

# Slide 5: Deployment, Security & Operations
## Cloud Setup and Access Controls

- **Deployment:** Frontend and backend are deployed on Render; PostgreSQL database and authentication run on Supabase.
- **Configuration & Security:** API keys and secrets are stored in environment variables; HTTPS, CORS policies, JWT authentication, and row-level database security are configured.
- **Admin View:** A password-protected Admin console displays task completion rates, response times, token usage, and recent database tasks.
- **Continuous Integration:** GitHub Actions runs backend tests and frontend builds automatically on repository updates.

---

# Slide 6: Project Limitations & Future Enhancements
## Current Scope and Next Steps

- **Limitations:**
  - External data providers can rate-limit shared cloud servers (mitigated using fallback data sources).
  - The default 3-month timeframe reflects short-to-medium trends rather than full multi-year cycles.
  - Current stock search and news feeds are focused on NSE-listed Indian equities.
- **Future Enhancements:**
  - Automated watchlist alerts for price movements, indicator thresholds, or major news.
  - Direct integration of official NSE/BSE quarterly filings and side-by-side peer comparison.

---

# Slide 7: Live Application Demo
## End-to-End Walkthrough

1. Search an NSE stock on the search page and view the quick 3-month summary.
2. Open the dashboard to inspect the interactive price chart, financial ratios, risk metrics, and news sources.
3. Review the consolidated Report tab and individual Fundamental, Technical, News, and Risk tabs.
4. Download the full PDF report, save the stock to Watchlist, revisit Research History, and view metrics in the Admin console.
