from typing import Dict, Any, List
import os, re
import pandas as pd
import pdfplumber
import docx

NUMERIC_LINE = re.compile(r"[\d,]+(\.\d+)?")

def _read_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df

def _read_xlsx(path: str) -> pd.DataFrame:
    df = pd.read_excel(path)
    return df

def _read_pdf(path: str) -> Dict[str, Any]:
    texts: List[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text() or ""
            if t.strip():
                texts.append(t)
    return {"text": "\n".join(texts)}

def _read_docx(path: str) -> Dict[str, Any]:
    document = docx.Document(path)
    paras = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    return {"text": "\n".join(paras)}

def normalize_frames(frames: List[pd.DataFrame]) -> pd.DataFrame:
    # Heuristics to coerce to schema {date, value}
    out = []
    for df in frames:
        df = df.copy()
        # date column
        date_col = None
        for c in df.columns:
            if str(c).lower() in ("date","timestamp","period"):
                date_col = c; break
        if date_col is None:
            for c in df.columns:
                try:
                    pd.to_datetime(df[c])
                    date_col = c; break
                except Exception:
                    pass
        if date_col is not None:
            df["date"] = pd.to_datetime(df[date_col], errors="coerce")
        else:
            df["date"] = pd.NaT
        # value column
        val_col = None
        for c in df.columns:
            if str(c).lower() in ("amount","value","revenue","sales","close","price"):
                val_col = c; break
        if val_col is None:
            num_cols = df.select_dtypes(include=["number"]).columns
            val_col = num_cols[0] if len(num_cols)>0 else None
        if val_col is None:
            continue
        tmp = pd.DataFrame({"date": df["date"], "value": pd.to_numeric(df[val_col], errors="coerce")})
        out.append(tmp)
    if not out:
        return pd.DataFrame(columns=["date","value"]).astype({"date":"datetime64[ns]","value":"float"})
    res = pd.concat(out, ignore_index=True)
    res = res.dropna(subset=["value"]).sort_values("date")
    return res

def load_folder(folder: str) -> Dict[str, Any]:
    frames: List[pd.DataFrame] = []
    texts: List[str] = []
    blobs: Dict[str, Any] = {}
    for root, _, files in os.walk(folder):
        for f in files:
            p = os.path.join(root, f)
            ext = os.path.splitext(f)[1].lower()
            try:
                if ext == ".csv":
                    frames.append(_read_csv(p))
                elif ext in (".xlsx", ".xls"):
                    frames.append(_read_xlsx(p))
                elif ext == ".pdf":
                    texts.append(_read_pdf(p)["text"])
                elif ext == ".docx":
                    texts.append(_read_docx(p)["text"])
            except Exception as e:
                blobs.setdefault("errors", []).append({"file": p, "error": str(e)})
    normalized = normalize_frames(frames)
    blobs.update({"frame": normalized.to_dict(orient="list"), "texts": texts})
    return blobs
