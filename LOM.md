# Letter of Methodology (LOM)

## Objective
Build a multi‑agent financial analysis system using **Agno** that ingests **CSV/XLSX/PDF/DOCX**, lets three expert agents collaborate, and emits a structured **PDF report** with KPIs, risks, and strategy.

## Agent Design
- **Data Analyst Agent**
  - **Goal**: Clean, normalize, and analyze raw financials; compute KPIs.
  - **Tools**: `load_files`, `compute_kpis`, `summarize_documents`.
  - **Outputs**: Data dictionary (frames), KPI dict, short notes.

- **Risk Evaluator Agent**
  - **Goal**: Quantify market/operational risks and stress indicators.
  - **Tools**: `evaluate_risk` (volatility, VaR, drawdowns), `liquidity_profile`.
  - **Outputs**: Risk metrics + commentary.

- **Market Strategist Agent**
  - **Goal**: Translate KPIs & risk to actionable positioning and scenarios.
  - **Tools**: `strategy_recommendations` (scenarios, allocations, watchlist).
  - **Outputs**: Strategy notes + scenario table.

- **Lead Analyst (Team Leader)**
  - **Goal**: Coordinate the team (Agno **Team** in `collaborate` mode), merge artifacts, and approve the final brief fed to the report generator.

## Data Handling Flow
1. **Ingestion** (`data_loader.py`)
   - CSV/XLSX → `pandas.read_*`, type inference, date parsing, column unification.
   - PDF → `pdfplumber` text extraction; basic table detection for numeric lines.
   - DOCX → `python-docx` extraction; heuristics for bullets and sections.
2. **Normalization**
   - Frames stacked into canonical schema: `date`, `account`, `value`, `currency`.
   - Derived features: rolling sums, returns, volatility.
3. **Analysis**
   - KPIs: revenue growth (YoY/MoM), average/volatility of series, CAGR estimate.
   - Risk: historical VaR (normal approx), max drawdown, downside deviation.
4. **Coordination (Agno)**
   - Agents call Python tools via `@tool`. Artifacts cached under `build/artifacts/`.
   - Team leader synthesizes and resolves conflicts; produces a consolidated JSON.
5. **Reporting**
   - `report.py` formats a branded PDF with title page, KPIs table, risk panel, strategy bullets, and appendices.
   - Embeds provenance: which agent produced which section.

## Why Agno
- **Teams & Tools** provide clean separation of expertise with light orchestration overhead.  
- **Speed & Simplicity** vs graph-heavy alternatives keeps the codebase compact.  
- **Model agnostic** — works with OpenAI/Groq/Anthropic (switch by env).

## Performance & Reliability
- Vectorized `pandas` ops; lazy parsing for big files; sampling for VaR if rows > 1e6.
- Input validation & schema checks, graceful fallbacks for PDFs with weak text.
- Deterministic report layout; reproducible artifacts on disk.

## Extensibility
- Add agents (e.g., ESG Analyst) and tools without plumbing changes.
- Swap model providers by environment only.
- Plug in real financial APIs (yfinance, AlphaVantage) if needed.

## Limitations
- PDF extraction quality depends on source formatting.
- VaR uses a historical/normal approximation for speed (can be upgraded).
