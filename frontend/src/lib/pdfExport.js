import { jsPDF } from 'jspdf'
import autoTable from 'jspdf-autotable'
import Plotly from 'plotly.js-dist-min'

function fmtNum(val, suffix = '') {
  if (val === null || val === undefined || val === '') return 'N/A'
  return `${val}${suffix}`
}

function fmtCrores(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return 'N/A'
  const cr = Number(val) / 1e7
  return `INR ${cr.toLocaleString('en-IN', { maximumFractionDigits: 0 })} Cr`
}

function sanitizePdfText(text) {
  if (!text) return ''
  return String(text)
    .replace(/₹/g, 'INR ')
    .replace(/[\u2018\u2019]/g, "'")
    .replace(/[\u201C\u201D]/g, '"')
    .replace(/[\u2013\u2014]/g, '-')
    .replace(/\u2022/g, '-')
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '$1 ($2)')
    .replace(/`([^`]+)`/g, '$1')
}

function renderMarkdownSection(doc, title, markdown, state, checkPage) {
  checkPage(18)
  doc.setFillColor(241, 245, 249)
  doc.roundedRect(14, state.y, 182, 8.5, 1.5, 1.5, 'F')
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(11)
  doc.setTextColor(15, 23, 42)
  doc.text(sanitizePdfText(title), 17, state.y + 5.8)
  state.y += 12

  const raw = (markdown || 'Report content unavailable.').split('\n')
  raw.forEach((line) => {
    const trimmed = line.trim()
    if (!trimmed) {
      state.y += 2
      return
    }

    if (trimmed.startsWith('###') || trimmed.startsWith('##')) {
      const heading = sanitizePdfText(trimmed.replace(/^#+\s*/, '').replace(/\*\*/g, ''))
      checkPage(10)
      doc.setFont('helvetica', 'bold')
      doc.setFontSize(10)
      doc.setTextColor(26, 86, 219)
      doc.text(heading, 14, state.y)
      state.y += 5.2
      return
    }

    const isBullet = trimmed.startsWith('- ') || trimmed.startsWith('* ')
    const cleanLine = sanitizePdfText((isBullet ? trimmed.slice(2) : trimmed).replace(/\*\*/g, ''))
    const xPos = isBullet ? 18 : 14
    const maxW = isBullet ? 176 : 182
    const wrapped = doc.splitTextToSize(cleanLine, maxW)

    checkPage(wrapped.length * 4.6 + 2)
    doc.setFont('helvetica', 'normal')
    doc.setFontSize(9.2)
    doc.setTextColor(51, 65, 85)
    if (isBullet) {
      doc.text('-', 14.5, state.y)
    }
    doc.text(wrapped, xPos, state.y)
    state.y += wrapped.length * 4.4 + 1.4
  })
  state.y += 4
}

export async function exportComprehensiveStockPdf(researchData, fallbackSymbol = 'STOCK') {
  const doc = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' })
  const pageH = doc.internal.pageSize.getHeight()
  const state = { y: 14 }

  const checkPage = (needed = 16) => {
    if (state.y + needed > pageH - 16) {
      doc.addPage()
      state.y = 16
    }
  }

  const resolved = researchData?.resolved || {}
  const ticker = (resolved.symbol || fallbackSymbol).toUpperCase()
  const yfSymbol = resolved.yfinance_symbol || `${ticker}.NS`
  const company = resolved.company_name || ticker
  const period = (researchData?.period || '3mo').toUpperCase()
  const tech = researchData?.technical || {}
  const fund = researchData?.fundamentals || {}
  const risk = researchData?.risk || {}
  const report = researchData?.report || {}
  const agents = researchData?.agents || {}
  const newsList = agents?.news?.articles?.length ? agents.news.articles : (researchData?.news || [])

  // Header Banner
  doc.setFillColor(15, 23, 42)
  doc.rect(0, 0, 210, 32, 'F')
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(17)
  doc.setTextColor(255, 255, 255)
  doc.text(sanitizePdfText(`${company} (${yfSymbol})`), 14, 13)

  doc.setFont('helvetica', 'normal')
  doc.setFontSize(9.5)
  doc.setTextColor(203, 213, 225)
  doc.text(
    `StockSage Comprehensive Multi-Agent Research Report | ${resolved.exchange || 'NSE'} | Period: ${period}`,
    14,
    20
  )
  const stance = report.recommendation || 'NEUTRAL'
  const conf = report.confidence_score != null ? `${Math.round(report.confidence_score * 100)}%` : 'N/A'
  doc.text(
    `Generated: ${new Date().toLocaleString('en-IN')} | Advisory Stance: ${stance} (Confidence: ${conf})`,
    14,
    26.5
  )
  state.y = 39

  // Executive Snapshot KPI Table
  autoTable(doc, {
    startY: state.y,
    theme: 'grid',
    headStyles: { fillColor: [26, 86, 219], fontSize: 8.5 },
    bodyStyles: { fontSize: 8.5, textColor: [30, 41, 59] },
    head: [['Latest Close', 'Period Return', 'P/E Ratio', 'P/B Ratio', 'ROE', 'RSI (14)', 'Risk Level', 'Max Drawdown']],
    body: [[
      tech.latest_price != null ? `INR ${tech.latest_price}` : 'N/A',
      fmtNum(tech.period_return_pct, '%'),
      fmtNum(fund?.valuation?.pe_ratio),
      fmtNum(fund?.valuation?.pb_ratio),
      fmtNum(fund?.profitability?.roe_pct, '%'),
      fmtNum(tech?.indicators?.rsi14),
      risk.risk_level || 'N/A',
      fmtNum(risk?.metrics?.max_drawdown_pct, '%'),
    ]],
    margin: { left: 14, right: 14 },
  })
  state.y = doc.lastAutoTable.finalY + 7

  // Embed live Plotly Chart PNG if available
  const chartEl = document.getElementById('stocksage-price-chart')
  if (chartEl && chartEl.data) {
    try {
      const imgData = await Plotly.toImage(chartEl, {
        format: 'png',
        width: 1100,
        height: 480,
        scale: 2,
      })
      checkPage(88)
      doc.setFont('helvetica', 'bold')
      doc.setFontSize(10.5)
      doc.setTextColor(15, 23, 42)
      doc.text(`Price & Technical Indicator Chart (${yfSymbol}, ${period})`, 14, state.y)
      state.y += 3
      doc.addImage(imgData, 'PNG', 14, state.y, 182, 79)
      state.y += 85
    } catch {
      // Skip chart image if Plotly canvas could not serialize
    }
  }

  // Report 1 of 5: Consolidated Advisor Synthesis
  renderMarkdownSection(
    doc,
    '1. Consolidated Supervisor & Advisor Report',
    report.report_markdown || report.executive_summary,
    state,
    checkPage
  )

  // Raw Data & Metrics Tables
  checkPage(45)
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(11)
  doc.setTextColor(15, 23, 42)
  doc.text('Quantitative Fundamentals, Technicals & Risk Data', 14, state.y)
  state.y += 4

  autoTable(doc, {
    startY: state.y,
    theme: 'striped',
    headStyles: { fillColor: [30, 41, 59], fontSize: 8.5 },
    bodyStyles: { fontSize: 8.2 },
    head: [['Fundamental Metric', 'Value', 'Technical / Risk Metric', 'Value']],
    body: [
      ['Market Cap', fmtCrores(fund?.valuation?.market_cap), 'SMA (20)', fmtNum(tech?.indicators?.sma20)],
      ['EPS', fmtNum(fund?.valuation?.eps), 'SMA (50)', fmtNum(tech?.indicators?.sma50)],
      ['Dividend Yield', fmtNum(fund?.valuation?.dividend_yield_pct, '%'), 'EMA (20)', fmtNum(tech?.indicators?.ema20)],
      ['Operating Margin', fmtNum(fund?.profitability?.operating_margin_pct, '%'), 'MACD / Signal', `${fmtNum(tech?.indicators?.macd)} / ${fmtNum(tech?.indicators?.macd_signal)}`],
      ['Net Margin', fmtNum(fund?.profitability?.net_margin_pct, '%'), 'Annualized Volatility', fmtNum(risk?.metrics?.annualized_volatility_pct, '%')],
      ['Revenue Growth (YoY)', fmtNum(fund?.growth?.revenue_growth_yoy_pct, '%'), '95% Daily VaR', fmtNum(risk?.metrics?.var_95_daily_pct, '%')],
      ['Earnings Growth (YoY)', fmtNum(fund?.growth?.earnings_growth_yoy_pct, '%'), 'Sharpe Ratio Proxy', fmtNum(risk?.metrics?.sharpe_ratio_proxy)],
      ['Debt-to-Equity / Current', `${fmtNum(fund?.financial_stability?.debt_to_equity)} / ${fmtNum(fund?.financial_stability?.current_ratio)}`, 'Trend Direction', sanitizePdfText((tech?.signals?.overall_trend || 'N/A').toUpperCase())],
    ],
    margin: { left: 14, right: 14 },
  })
  state.y = doc.lastAutoTable.finalY + 7

  const histFin = fund?.historical_financials || []
  if (histFin.length > 0) {
    checkPage(35)
    autoTable(doc, {
      startY: state.y,
      theme: 'striped',
      headStyles: { fillColor: [30, 41, 59], fontSize: 8.5 },
      bodyStyles: { fontSize: 8.2 },
      head: [['Financial Period', 'Total Revenue', 'Net Income']],
      body: histFin.map((row) => [row.period, fmtCrores(row.revenue), fmtCrores(row.net_income)]),
      margin: { left: 14, right: 14 },
    })
    state.y = doc.lastAutoTable.finalY + 7
  }

  // Reports 2 to 5: All 4 Individual Agents
  renderMarkdownSection(
    doc,
    '2. Fundamental Analysis Agent Report',
    agents?.fundamental?.report_markdown || agents?.fundamental?.summary,
    state,
    checkPage
  )
  renderMarkdownSection(
    doc,
    '3. Technical Analysis Agent Report',
    agents?.technical?.report_markdown || agents?.technical?.summary,
    state,
    checkPage
  )
  renderMarkdownSection(
    doc,
    '4. News & Sentiment Agent Report',
    agents?.news?.report_markdown || agents?.news?.summary,
    state,
    checkPage
  )
  renderMarkdownSection(
    doc,
    '5. Risk Analysis Agent Report',
    agents?.risk?.report_markdown || agents?.risk?.summary,
    state,
    checkPage
  )

  // News & Source Citations Table
  if (newsList.length > 0) {
    checkPage(40)
    doc.setFont('helvetica', 'bold')
    doc.setFontSize(11)
    doc.setTextColor(15, 23, 42)
    doc.text('Grounding News & External Sources', 14, state.y)
    state.y += 4

    autoTable(doc, {
      startY: state.y,
      theme: 'grid',
      headStyles: { fillColor: [30, 41, 59], fontSize: 8.2 },
      bodyStyles: { fontSize: 7.8, cellPadding: 2 },
      columnStyles: {
        0: { cellWidth: 72 },
        1: { cellWidth: 30 },
        2: { cellWidth: 22 },
        3: { cellWidth: 58 },
      },
      head: [['Headline', 'Publisher / Sentiment', 'Date', 'Source URL']],
      body: newsList.slice(0, 12).map((n) => [
        sanitizePdfText(n.title || ''),
        sanitizePdfText(`${n.publisher || 'Source'}${n.sentiment ? ` (${n.sentiment.toUpperCase()})` : ''}`),
        n.published_at ? String(n.published_at).slice(0, 10) : 'Recent',
        String(n.source_url || ''),
      ]),
      margin: { left: 14, right: 14 },
    })
  }

  // Page Footers
  const pageCount = doc.internal.getNumberOfPages()
  for (let i = 1; i <= pageCount; i += 1) {
    doc.setPage(i)
    doc.setFont('helvetica', 'normal')
    doc.setFontSize(8)
    doc.setTextColor(148, 163, 184)
    doc.text('StockSage AI Research Advisory - Informational Use Only (Not a Registered Broker)', 14, pageH - 8)
    doc.text(`Page ${i} of ${pageCount}`, 196, pageH - 8, { align: 'right' })
  }

  doc.save(`StockSage_${ticker}_Research_Report.pdf`)
}
