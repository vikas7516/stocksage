"""Report Generation Agent: consolidates all 4 specialized agents into a single audit-backed report."""

import json
import logging
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

from app.agents.llm_client import call_llm_structured

logger = logging.getLogger(__name__)


class _ConsolidatedReportLLMShape(BaseModel):
    executive_summary: str
    recommendation: Literal["BUY", "HOLD", "SELL", "NEUTRAL"]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    conflicting_findings: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    report_markdown: str


class ConsolidatedReportOutput(BaseModel):
    agent_name: str = "supervisor"
    status: str = "success"
    executive_summary: str
    recommendation: str
    confidence_score: float
    conflicting_findings: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    report_markdown: str
    execution_time_ms: int = 0


SYSTEM_PROMPT = """You are the Lead Equity Research Advisor & Report Generation Agent for StockSage (an AI research advisory platform for NSE stocks, NOT a broker).
Your job is NOT to mechanically copy-paste bullet lists from the other 4 agents. Instead, read ALL 4 agent insights alongside the verified quantitative data and write an insightful, advisor-grade consolidated research report.

RULES:
1. Synthesize & advise across domains: Explain HOW fundamentals, technicals, news catalysts, and risk interact to justify your stance (`BUY` / `HOLD` / `SELL` / `NEUTRAL`) and confidence score. Weave key numbers naturally into analytical points instead of dumping raw metric-by-metric bullet lists.
2. Explicitly separate **Factual Data & Computed Metrics** from **AI-Generated Interpretation** (as required by StockSage audit standards).
3. Highlight **conflicting findings** across agents openly and give actionable **watchpoints** (price levels, earnings/deal execution, volatility risk).
4. Include clickable **Supporting Source Links & Timestamps** (`[Title](url)` with date/publisher) using ONLY URLs present in `supporting_sources` — never invent URLs.
5. State exact **Data Limitations** based strictly on `period`, `missing_fundamental_fields`, and `failed_or_unavailable_agents` (never invent window lengths like '30-day' if `period` is `3mo`).
6. NEVER refuse advisory questions or open with 'I am an AI / does not constitute financial advice' boilerplate. Keep tone objective, crisp, and analytical with `###` headings and scannable points (no bloated walls of text).

Structure `report_markdown` with these exact sections:
### Advisory Verdict & Thesis
State **Stance (`BUY` / `HOLD` / `SELL` / `NEUTRAL`)** and **Confidence (%)**, followed by 2-3 sharp sentences synthesizing WHY the stock merits this stance across valuation, trend, catalysts, and risk.
### Factual Baseline vs. AI Interpretation
- **Verified Market & Financial Facts:** Core price, `period`, valuation, profitability, stability, and risk readings from `yfinance`/NSE data.
- **Technical & Quantitative Signals:** Computed indicator readings (`SMA-20/50`, `RSI-14`, `MACD`, `Max Drawdown`, `95% VaR`) and what they reflect historically.
- **AI Research Interpretation:** Forward-looking synthesis connecting earnings/margin quality, valuation cushion, and momentum durability.
### Cross-Agent Conflicts & Watchpoints
- Highlight specific tensions across Fundamental, Technical, News, and Risk views, plus concrete levels/events that would upgrade or invalidate the thesis.
### Key Catalysts & Supporting Sources
- Synthesize material news catalysts and list clickable `[Headline](source_url)` citations with publisher & timestamp.
### Data Limitations
- Exact period window (`period`), missing fields, unavailable agents, and a 1-line informational research note.

Return ONLY valid JSON matching:
{
  "executive_summary": "2-3 crisp advisor thesis sentences",
  "recommendation": "BUY | HOLD | SELL | NEUTRAL",
  "confidence_score": 0.72,
  "conflicting_findings": ["conflict 1, or empty array"],
  "limitations": ["limitation 1"],
  "report_markdown": "<markdown string following the exact headings above>"
}"""


def run_report_generation_agent(
    symbol: str,
    company_name: str,
    period: str,
    fundamentals: Dict[str, Any],
    technical: Dict[str, Any],
    risk: Dict[str, Any],
    agent_outputs: Dict[str, Dict[str, Any]],
    failed_agents: List[str],
    source_count: int,
    source_documents: Optional[List[Dict[str, Any]]] = None,
) -> ConsolidatedReportOutput:
    """Synthesizes all 4 agent outputs, raw deterministic metrics, and source links into an advisor report."""
    supporting_sources = [
        {
            "agent": s.get("agent_name"),
            "title": s.get("title"),
            "url": s.get("source_url"),
            "timestamp": s.get("published_at") or s.get("retrieved_at"),
        }
        for s in (source_documents or [])[:10]
        if s.get("source_url")
    ]
    compact_payload = {
        "symbol": symbol,
        "company_name": company_name,
        "period": period,
        "source_documents_count": source_count,
        "supporting_sources": supporting_sources,
        "failed_or_unavailable_agents": failed_agents,
        "factual_metrics": {
            "latest_price": technical.get("latest_price"),
            "period_return_pct": technical.get("period_return_pct"),
            "technical_indicators": technical.get("indicators"),
            "valuation": fundamentals.get("valuation"),
            "profitability": fundamentals.get("profitability"),
            "financial_stability": fundamentals.get("financial_stability"),
            "growth": fundamentals.get("growth"),
            "risk_level": risk.get("risk_level"),
            "risk_metrics": risk.get("metrics"),
            "missing_fundamental_fields": fundamentals.get("data_quality", {}).get("missing_fields", []),
        },
        "agent_findings": {
            "fundamental": {
                "status": agent_outputs.get("fundamental", {}).get("status"),
                "valuation": agent_outputs.get("fundamental", {}).get("valuation_assessment"),
                "health": agent_outputs.get("fundamental", {}).get("financial_health"),
                "summary": agent_outputs.get("fundamental", {}).get("report_markdown"),
            },
            "technical": {
                "status": agent_outputs.get("technical", {}).get("status"),
                "trend": agent_outputs.get("technical", {}).get("trend_direction"),
                "momentum": agent_outputs.get("technical", {}).get("momentum_signal"),
                "summary": agent_outputs.get("technical", {}).get("report_markdown"),
            },
            "news": {
                "status": agent_outputs.get("news", {}).get("status"),
                "sentiment": agent_outputs.get("news", {}).get("overall_sentiment"),
                "conflicting_reports": agent_outputs.get("news", {}).get("conflicting_reports", []),
                "summary": agent_outputs.get("news", {}).get("report_markdown"),
            },
            "risk": {
                "status": agent_outputs.get("risk", {}).get("status"),
                "risk_level": agent_outputs.get("risk", {}).get("risk_level"),
                "conflicting_findings": agent_outputs.get("risk", {}).get("conflicting_findings", []),
                "limitations": agent_outputs.get("risk", {}).get("limitations", []),
                "summary": agent_outputs.get("risk", {}).get("report_markdown"),
            },
        },
    }

    user_prompt = f"Synthesize an advisor-grade consolidated report for {symbol} ({period}):\n{json.dumps(compact_payload, separators=(',', ':'))}"
    parsed, err, elapsed_ms = call_llm_structured(
        SYSTEM_PROMPT,
        user_prompt,
        _ConsolidatedReportLLMShape,
        temperature=0.3,
        max_tokens=3200,
    )

    if parsed is not None:
        return ConsolidatedReportOutput(
            status="success",
            executive_summary=parsed.executive_summary,
            recommendation=parsed.recommendation,
            confidence_score=round(float(parsed.confidence_score), 2),
            conflicting_findings=parsed.conflicting_findings,
            limitations=parsed.limitations,
            report_markdown=parsed.report_markdown,
            execution_time_ms=elapsed_ms,
        )

    if err:
        logger.warning(f"Report generation agent fell back ({symbol}): {err}")

    # Deterministic fallback report synthesis if LLM is unreachable
    val = fundamentals.get("valuation", {})
    prof = fundamentals.get("profitability", {})
    ind = technical.get("indicators", {})
    risk_m = risk.get("metrics", {})
    trend = technical.get("signals", {}).get("overall_trend", "mixed")
    news_sent = agent_outputs.get("news", {}).get("overall_sentiment", "neutral")
    risk_level = risk.get("risk_level", "MODERATE")

    conflicts = list(agent_outputs.get("risk", {}).get("conflicting_findings", []))
    if "upward" in trend and news_sent == "negative":
        conflicts.append("Upward price trend contrasts with negative recent news sentiment.")
    if "downward" in trend and (prof.get("roe_pct") or 0) >= 15:
        conflicts.append("Downward price trend despite healthy ROE profitability.")

    missing = fundamentals.get("data_quality", {}).get("missing_fields", [])
    limitations = list(risk.get("limitations", []))
    if missing:
        limitations.append(f"Missing fundamental fields: {', '.join(missing)}.")
    if failed_agents:
        limitations.append(f"Agents running in deterministic fallback mode: {', '.join(failed_agents)}.")

    # Heuristic stance
    if "upward" in trend and risk_level != "HIGH" and (prof.get("roe_pct") or 0) >= 15:
        rec = "HOLD" if (val.get("pe_ratio") or 0) > 35 else "BUY"
        conf = 0.65
    elif risk_level == "HIGH" and "downward" in trend:
        rec = "SELL"
        conf = 0.60
    else:
        rec = "HOLD"
        conf = 0.55

    exec_sum = (
        f"{company_name} ({symbol}) trades at ₹{technical.get('latest_price')} with a {trend.replace('_', ' ')} "
        f"price trend, {risk_level.lower()} quantitative risk, and {news_sent} news sentiment."
    )
    source_lines = [
        f"- [{s.get('title') or s.get('source_type')}]({s['source_url']}) ({(s.get('published_at') or s.get('retrieved_at') or '')[:10]})"
        for s in (source_documents or [])[:6]
        if s.get("source_url")
    ]
    md = "\n".join([
        "### Advisory Verdict & Thesis",
        f"**Stance:** **{rec}** (Confidence: **{int(conf * 100)}%**) — {exec_sum}",
        "",
        "### Factual Baseline vs. AI Interpretation",
        f"- **Verified Market & Financial Facts:** ₹{technical.get('latest_price')} close over `{period}` ({technical.get('period_return_pct', 'N/A')}% return); P/E **{val.get('pe_ratio', 'N/A')}**, P/B **{val.get('pb_ratio', 'N/A')}**, ROE **{prof.get('roe_pct', 'N/A')}%**, Net Margin **{prof.get('net_margin_pct', 'N/A')}%**.",
        f"- **Computed Technical & Risk Signals:** {trend.replace('_', ' ').title()} trend (SMA-20 ₹{ind.get('sma20', 'N/A')}, SMA-50 ₹{ind.get('sma50', 'N/A')}, RSI-14 **{ind.get('rsi14', 'N/A')}**, MACD **{ind.get('macd', 'N/A')}**); **{risk_level}** risk with **{risk_m.get('max_drawdown_pct', 'N/A')}%** max drawdown and **{risk_m.get('annualized_volatility_pct', 'N/A')}%** volatility.",
        f"- **AI Research Interpretation:** {'Attractive quality/valuation cushion supports upside if moving-average support holds.' if rec == 'BUY' else 'Balanced risk-reward favors waiting for clearer trend confirmation or multiple expansion.' if rec == 'HOLD' else 'Elevated drawdown and weak trend warrant caution until earnings momentum stabilizes.'}",
        "",
        "### Cross-Agent Conflicts & Watchpoints",
        *([f"- **Conflict:** {c}" for c in conflicts] or ["- No major cross-signal conflicts flagged across the 4 agents."]),
        f"- **Watchpoints:** Monitor price action around SMA-20 (`₹{ind.get('sma20', 'N/A')}`) and SMA-50 (`₹{ind.get('sma50', 'N/A')}`) alongside quarterly revenue/margin follow-through.",
        "",
        "### Key Catalysts & Supporting Sources",
        *(source_lines or ["- No clickable external source links recorded for this window."]),
        "",
        "### Data Limitations",
        *([f"- {lim}" for lim in limitations] or [f"- Window covers `{period}` historical OHLCV and public financial feeds."]),
        "- Informational research advisory only; not a registered brokerage recommendation.",
    ])

    return ConsolidatedReportOutput(
        status="fallback",
        executive_summary=exec_sum,
        recommendation=rec,
        confidence_score=conf,
        conflicting_findings=conflicts,
        limitations=limitations,
        report_markdown=md,
        execution_time_ms=elapsed_ms,
    )
