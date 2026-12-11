"""Report Generation Agent: consolidates all 4 specialized agents into a single audit-backed report."""

import json
import logging
from typing import Any, Dict, List, Literal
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


SYSTEM_PROMPT = """You are the Report Generation & Supervisor Synthesis Agent for StockSage (an NSE equity research advisory platform, NOT a broker).
Consolidate the verified findings from Fundamental, Technical, News & Sentiment, and Risk agents into ONE clear, structured final research report.

RULES:
1. Clearly separate **factual metrics / computed indicators** from **AI interpretations**.
2. Highlight **conflicting findings** across agents openly (never hide disagreements).
3. Include **data limitations & uncertainty** (missing fields, failed/unavailable agents, short window).
4. Keep formatting concise and scannable in Markdown (`###` headings, short bullets `- `, bold numbers — NO long paragraphs).
5. `recommendation` must be one of `BUY`, `HOLD`, `SELL`, `NEUTRAL` (research advisory stance) with a realistic `confidence_score` between 0.0 and 1.0.

Structure `report_markdown` strictly with these headings:
### Executive Summary
1-2 crisp sentences + advisory stance (`BUY` / `HOLD` / `SELL` / `NEUTRAL`) and confidence.
### Company & Valuation Snapshot
- Bullet summary of factual price, P/E, P/B, ROE, growth, and debt.
### Technical & Trend Signals
- Bullet summary of moving averages, RSI, MACD, and historical trend.
### News & Corporate Catalysts
- Bullet summary of key events with publisher/date context (or note if unavailable).
### Risk & Conflicting Findings
- Drawdown, volatility, VaR, and any cross-agent disagreements.
### Limitations & Disclaimer
- Explicit data gaps and brief informational-use advisory note.

Return ONLY valid JSON matching:
{
  "executive_summary": "2-3 concise sentences",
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
) -> ConsolidatedReportOutput:
    """Synthesizes all 4 agent outputs and raw deterministic metrics into a consolidated report."""
    compact_payload = {
        "symbol": symbol,
        "company_name": company_name,
        "period": period,
        "source_documents_count": source_count,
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

    user_prompt = f"Consolidate all research findings for {symbol}:\n{json.dumps(compact_payload, separators=(',', ':'))}"
    parsed, err, elapsed_ms = call_llm_structured(SYSTEM_PROMPT, user_prompt, _ConsolidatedReportLLMShape)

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
    md = "\n".join([
        "### Executive Summary",
        f"{exec_sum} Advisory stance: **{rec}** (Confidence: **{int(conf * 100)}%**).",
        "",
        "### Company & Valuation Snapshot",
        f"- **Valuation:** P/E **{val.get('pe_ratio', 'N/A')}**, P/B **{val.get('pb_ratio', 'N/A')}**",
        f"- **Profitability:** ROE **{prof.get('roe_pct', 'N/A')}%**, Net Margin **{prof.get('net_margin_pct', 'N/A')}%**",
        "",
        "### Technical & Trend Signals",
        f"- **Trend:** {trend.replace('_', ' ').title()} (SMA-20: ₹{ind.get('sma20', 'N/A')}, SMA-50: ₹{ind.get('sma50', 'N/A')})",
        f"- **Momentum:** RSI-14 at **{ind.get('rsi14', 'N/A')}**, MACD **{ind.get('macd', 'N/A')}**",
        "",
        "### Risk & Conflicting Findings",
        f"- **Risk Profile:** **{risk_level}** (Max Drawdown **{risk_m.get('max_drawdown_pct', 'N/A')}%**, Volatility **{risk_m.get('annualized_volatility_pct', 'N/A')}%**)",
        *([f"- **Conflict:** {c}" for c in conflicts] or ["- No major cross-signal conflicts flagged."]),
        "",
        "### Limitations & Disclaimer",
        *([f"- {lim}" for lim in limitations] or ["- Based on 3-month historical OHLCV and public financial feeds."]),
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
