from typing import List, Dict, Any
import os
from agno.agent import Agent
from agno.team import Team
from agno.models.openai import OpenAIChat
from agno.tools import tool

# ---- Tool functions are injected into agents ----
# The actual implementations are imported in orchestrator to avoid circular deps.

@tool(name="compute_kpis", description="Compute key financial indicators from normalized data frames")
def compute_kpis_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    from .utils import compute_kpis
    return compute_kpis(payload)

@tool(name="evaluate_risk", description="Run risk analysis like volatility, VaR, drawdown")
def evaluate_risk_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    from .utils import evaluate_risk
    return evaluate_risk(payload)

@tool(name="strategy_recommendations", description="Generate market strategy scenarios based on KPIs and risks")
def strategy_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    from .utils import strategy_from_metrics
    return strategy_from_metrics(payload)

@tool(name="load_files", description="Load CSV/XLSX/PDF/DOCX under a directory into normalized frames")
def load_files_tool(input_dir: str) -> Dict[str, Any]:
    from .data_loader import load_folder
    return load_folder(input_dir)

@tool(name="summarize_documents", description="Summarize unstructured notes from DOCX/PDF text")
def summarize_documents_tool(text_blobs: List[str]) -> Dict[str, Any]:
    # Simple passthrough; let model summarize; keep for explicit tool call
    return {"notes": "\n\n".join(text_blobs)[:10000]}

def _model():
    model_id = os.getenv("MODEL_ID", "gpt-4o-mini")
    return OpenAIChat(id=model_id)

def build_agents():
    data_analyst = Agent(
        name="Data Analyst",
        role="Ingest financial files, normalize data, compute KPIs, and summarize docs.",
        model=_model(),
        tools=[load_files_tool, compute_kpis_tool, summarize_documents_tool],
        add_history_to_context=True,
        markdown=True,
        show_tool_calls=True,
    )

    risk_evaluator = Agent(
        name="Risk Evaluator",
        role="Quantify market and portfolio risks using provided metrics and history.",
        model=_model(),
        tools=[evaluate_risk_tool],
        add_history_to_context=True,
        markdown=True,
        show_tool_calls=True,
    )

    strategist = Agent(
        name="Market Strategist",
        role="Propose strategies, allocations, and scenarios using KPIs and risk outputs.",
        model=_model(),
        tools=[strategy_tool],
        add_history_to_context=True,
        markdown=True,
        show_tool_calls=True,
    )

    lead = Agent(
        name="Lead Analyst",
        role="Coordinate the team, resolve conflicts, and prepare a crisp executive brief.",
        model=_model(),
        add_history_to_context=True,
        markdown=True,
    )

    team = Team(
        name="Finance Analysis Team",
        leader=lead,
        members=[data_analyst, risk_evaluator, strategist],
        # default: collaborate mode (leader synthesizes members' outputs)
    )
    return team, {"data_analyst": data_analyst, "risk_evaluator": risk_evaluator, "strategist": strategist, "lead": lead}
