from typing import Dict, Any
import numpy as np
import pandas as pd

def _series_from_payload(payload: Dict[str, Any]) -> pd.Series:
    frame = payload.get("frame") or {}
    values = frame.get("value", [])
    if not values:
        return pd.Series([], dtype=float)
    s = pd.Series(values)
    return s

def compute_kpis(payload: Dict[str, Any]) -> Dict[str, Any]:
    s = _series_from_payload(payload)
    if s.empty:
        return {"kpis": {}, "notes": "No numeric series found."}
    total = float(s.sum())
    mean = float(s.mean())
    std = float(s.std(ddof=1)) if len(s) > 1 else 0.0
    growth = float((s.iloc[-1] - s.iloc[0]) / (abs(s.iloc[0]) + 1e-9)) if len(s) > 1 else 0.0
    returns = s.pct_change().dropna()
    vol = float(returns.std(ddof=1)) if len(returns) > 1 else 0.0
    cagr = (1 + growth) ** (12/ max(1, len(s))) - 1 if len(s) >= 12 else growth
    return {
        "kpis": {
            "total": total,
            "average": mean,
            "std": std,
            "growth": growth,
            "cagr_estimate": float(cagr),
            "return_volatility": vol,
        },
        "notes": "KPIs computed from primary numeric series (heuristic)."
    }

def evaluate_risk(payload: Dict[str, Any]) -> Dict[str, Any]:
    s = _series_from_payload(payload)
    if s.empty or len(s) < 3:
        return {"risk": {}, "notes": "Insufficient data for risk metrics."}
    returns = s.pct_change().dropna()
    mu = float(returns.mean())
    sigma = float(returns.std(ddof=1))
    var95 = float(- (mu - 1.65 * sigma))  # normal approx
    cum = (1+returns).cumprod()
    running_max = cum.cummax()
    drawdown = (cum / running_max) - 1.0
    mdd = float(drawdown.min())
    return {
        "risk": {
            "mean_return": mu,
            "volatility": sigma,
            "VaR_95": var95,
            "max_drawdown": mdd,
        },
        "notes": "Risk estimated via historical returns (normal approx for VaR)."
    }

def strategy_from_metrics(payload: Dict[str, Any]) -> Dict[str, Any]:
    kpis = payload.get("kpis", {})
    risk = payload.get("risk", {})
    vol = risk.get("volatility", 0.0)
    growth = kpis.get("growth", 0.0)
    if vol < 0.02 and growth > 0.05:
        stance = "Overweight growth; moderate leverage; tighten stops."
    elif vol < 0.05:
        stance = "Balanced exposure; dollar‑cost average; hedge tail risk."
    else:
        stance = "Underweight risk assets; raise cash; focus on value/defensives."
    scenarios = [
        {"name": "Bull", "allocation_note": "Increase equities +10%, cut cash."},
        {"name": "Base", "allocation_note": "Hold allocations; rebalance quarterly."},
        {"name": "Bear", "allocation_note": "Reduce equities −10%, add bonds +5%, cash +5%."},
    ]
    return {"strategy": {"stance": stance, "scenarios": scenarios}}
