# Agno Finance Multi‑Agent System

A production‑ready reference project using the **Agno** Multi‑Agent Framework to process heterogeneous financial data (CSV, Excel, PDF, DOCX), coordinate **three specialized agents** (Data Analyst, Risk Evaluator, Market Strategist), and generate a consolidated **PDF financial report**.

## ✨ Highlights
- Uses **Agno Teams** with a coordinating **Lead Analyst** and 3 expert agents.
- Robust **data ingestion layer** for CSV, XLSX, PDF, DOCX.
- Deterministic **agentic workflow** with tool calls for metrics, risk, and strategy.
- **Report generator** produces a clean PDF with KPIs, tables, and agent notes.
- CLI + Docker support. Works locally with OpenAI/Groq/Anthropic (pick one).

## Quickstart
```bash
# 1) Python 3.10+ recommended
python -m venv .venv && source .venv/bin/activate  # (Windows: .venv\Scripts\activate)

# 2) Install
pip install -U pip
pip install -r requirements.txt

# 3) Configure a model provider (pick ONE)
cp .env.example .env
# Edit .env and set OPENAI_API_KEY (or GROQ_API_KEY / ANTHROPIC_API_KEY)

# 4) Run on the provided sample files
python run.py data/sample
# Output: build/report/Financial_Report.pdf
```

## Inputs
Place files in any format under a folder and pass its path:
- `.csv` `.xlsx` → tabular time‑series or ledgers
- `.pdf` → text tables (pdfplumber extraction)
- `.docx` → narrative/notes (python-docx extraction)

## Outputs
- `build/report/Financial_Report.pdf` — final consolidated report
- `build/artifacts/` — intermediate JSON from each agent

## Architecture
- `src/agents.py` — Agno agents & team orchestration
- `src/data_loader.py` — readers for CSV/XLSX/PDF/DOCX → normalized frames
- `src/utils.py` — KPI calculations (growth, margins, volatility, VaR, etc.)
- `src/report.py` — PDF generation (ReportLab)
- `src/orchestrator.py` — end‑to‑end pipeline
- `run.py` — CLI entry

## Testing with your data
```bash
python run.py /path/to/your/folder
```

## Docker
```bash
docker build -t agno-finance .
docker run --rm -it -e OPENAI_API_KEY=$OPENAI_API_KEY -v $PWD:/app agno-finance python run.py data/sample
```

## Notes
- Agno allows tools as pure Python functions via `@tool` decorator; agents use them for metrics/risk/strategy.
- You can switch providers by changing env vars and model IDs.

## References
- Agno install & quickstart (docs)  
- Agno Teams and tools (@tool decorator)  

---
© 2025 — MIT License
