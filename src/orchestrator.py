from typing import Dict, Any
import json, os
from .agents import build_agents
from .report import build_pdf

ARTIFACTS_DIR = "build/artifacts"

def run_pipeline(input_dir: str) -> str:
    team, members = build_agents()

    # 1) Data Analyst: load files & compute KPIs via tools
    data_blob = members['data_analyst'].call_tool('load_files', input_dir)
    kpis_blob = members['data_analyst'].call_tool('compute_kpis', data_blob)

    # 2) Risk Evaluator: risk metrics
    risk_blob = members['risk_evaluator'].call_tool('evaluate_risk', data_blob)

    # 3) Strategist: scenarios
    strategy_blob = members['strategist'].call_tool('strategy_recommendations', {**kpis_blob, **risk_blob})

    # 4) Lead: executive summary
    summary_prompt = f"""
    You are the Lead Analyst. Summarize the financial health succinctly.
    KPIs: {json.dumps(kpis_blob.get('kpis',{}), indent=2)}
    Risk: {json.dumps(risk_blob.get('risk',{}), indent=2)}
    Strategy: {json.dumps(strategy_blob.get('strategy',{}), indent=2)}
    Produce 5-8 bullet points in crisp business language.
    """
    summary_text = members['lead'].run(summary_prompt).content

    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    with open(os.path.join(ARTIFACTS_DIR, 'data.json'), 'w') as f: json.dump(data_blob, f, indent=2)
    with open(os.path.join(ARTIFACTS_DIR, 'kpis.json'), 'w') as f: json.dump(kpis_blob, f, indent=2)
    with open(os.path.join(ARTIFACTS_DIR, 'risk.json'), 'w') as f: json.dump(risk_blob, f, indent=2)
    with open(os.path.join(ARTIFACTS_DIR, 'strategy.json'), 'w') as f: json.dump(strategy_blob, f, indent=2)

    bundle = {
        'executive_summary': summary_text,
        'kpis': kpis_blob.get('kpis', {}),
        'risk': risk_blob.get('risk', {}),
        'strategy': strategy_blob.get('strategy', {}),
        'notes': 'Processed with Agno multi-agent team.',
        'provenance': {
            'Data Analyst': kpis_blob.get('notes',''),
            'Risk Evaluator': risk_blob.get('notes',''),
            'Market Strategist': 'Heuristic scenarioing based on volatility/growth.'
        }
    }
    pdf_path = 'build/report/Financial_Report.pdf'
    build_pdf(pdf_path, bundle)
    return pdf_path
