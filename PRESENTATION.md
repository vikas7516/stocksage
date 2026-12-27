# Slide 1: StockSage — Final Milestone
## AI-Assisted Stock Research Platform

- **What It Is:** A web platform that researches Indian NSE-listed stocks using specialized AI agents and creates a single research report.
- **Final Milestone Goal:** Complete the research dashboard, add saved stocks, history, and PDF export, verify accuracy and speed, and deploy the site online.
- **Live Website:** https://stocksage-frontend-0wht.onrender.com/

---

# Slide 2: Research Dashboard
## Complete Stock View in One Workspace

- **Stock Search:** Users search NSE companies by name or symbol and see a quick 3-month overview before opening the full dashboard.
- **Charts & Financial Data:** Displays interactive price charts with trend indicators, company ratios, past revenue and profit records, risk metrics, and dated news links.
- **Agent Reports & Q&A:** Shows the combined final report alongside separate Fundamental, Technical, News, and Risk tabs, with a chat box for follow-up questions.

---

# Slide 3: Watchlist, History & PDF Download
## Workspace Features Completed

- **Saved Stocks (Watchlist):** Signed-in users can bookmark stocks they follow and reopen them anytime.
- **Research History:** Every completed analysis for a signed-in user is saved in the database so previous reports can be revisited later.
- **Full PDF Report:** Users can download a formatted PDF containing the stock chart, financial and risk tables, news sources, and all five reports.

---

# Slide 4: Testing & Evaluation
## Accuracy, Citations, Reliability, and Timing

- **Calculation Accuracy:** Verified financial, trend, and risk formulas against standard reference calculations (`8 / 8` checks passed).
- **Source & Citation Checks:** Tested stocks (`INFY`, `RELIANCE`, `HDFCBANK`) included `6` to `10` real source links with titles and dates.
- **Reliability & Recovery:** Confirmed automatic retry recovery when an agent fails, with all `38` automated checks passing.
- **Response Time & Monitoring:** Typical analysis completes in `5` to `14` seconds; a password-protected Admin page monitors completion rates, timings, and usage.

---

# Slide 5: Deployment, Limitations & Future Work
## Hosting Setup and Current Scope

- **Deployment & Setup:** Website and server run online on Render; user login and saved records run on Supabase with secret keys stored securely in environment settings.
- **Current Limitations:** External market feeds can throttle shared cloud servers, the default 3-month view focuses on recent trends, and only NSE companies are covered.
- **Future Enhancements:** Price and news alerts for saved stocks, official exchange filings, and side-by-side company comparisons.

---

# Slide 6: Live Demo Flow
## Application Walkthrough

1. Open the website and search for an NSE stock.
2. View the interactive price chart, ratios, risk summary, and news links on the dashboard.
3. Read the combined Report tab and the four specialist tabs, then download the complete PDF report.
4. Bookmark the stock in Watchlist, review saved History, and unlock the Admin summary page.
