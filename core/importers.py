"""Importação e extração de dados a partir de arquivos locais."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Dict, Tuple

import fitz
import pandas as pd
from PIL import Image

from core.validators import to_float

FIELD_PATTERNS = {
    "preco": [r"pre[çc]o", r"cota[çc][aã]o"],
    "lpa": [r"lpa", r"lucro\s+l[ií]quido\s+por\s+a[çc][aã]o", r"lucro\s+por\s+a[çc][aã]o"],
    "vpa": [r"vpa", r"valor\s+patrimonial\s+por\s+a[çc][aã]o"],
    "roe": [r"roe"],
    "dividendos_anuais": [r"dividendos", r"jcp"],
    "ebit": [r"ebit"],
    "ebitda": [r"ebitda"],
    "valor_mercado": [r"valor\s+de\s+mercado", r"market\s+cap"],
    "divida_liquida": [r"d[ií]vida\s+l[ií]quida"],
    "caixa": [r"caixa"],
    "capital_investido": [r"capital\s+investido"],
    "receita": [r"receita"],
    "indice_basileia": [r"[íi]ndice\s+de\s+basileia", r"[íi]ndice\s+de\s+basil[eé]ia"],
    "imobilizacao": [r"imobiliza[çc][aã]o"],
    "patrimonio_liquido": [r"patrim[oô]nio\s+l[ií]quido", r"\bpl\b"],
}

COLUMN_SYNONYMS = {
    "ticker": ["ticker", "código", "codigo"],
    "preco": ["preço", "preco", "cotação"],
    "lpa": ["lpa", "lucro por ação"],
    "vpa": ["vpa", "valor patrimonial"],
    "roe": ["roe"],
    "dividendos_anuais": ["dividendos", "jcp"],
    "ebit": ["ebit"],
    "ebitda": ["ebitda"],
    "valor_mercado": ["valor de mercado", "market cap"],
    "divida_liquida": ["dívida líquida", "divida liquida"],
    "caixa": ["caixa"],
    "capital_investido": ["capital investido"],
    "receita": ["receita"],
    "indice_basileia": ["índice de basileia", "indice de basileia"],
    "imobilizacao": ["imobilização", "imobilizacao"],
    "patrimonio_liquido": ["patrimônio líquido", "patrimonio liquido"],
}


def normalize_text(text: str) -> str:
    cleaned = text.replace("\u00a0", " ")
    cleaned = re.sub(r"[\t\r]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def extract_number(text: str) -> Tuple[str, float | None]:
    match = re.search(r"(-?\d+[\d\.]*,?\d*)", text)
    if not match:
        return "", None
    raw = match.group(1)
    return raw, to_float(raw)


def extract_fields_from_text(text: str, source: str) -> Tuple[Dict[str, float | str], Dict[str, Dict[str, str | float]]]:
    normalized = normalize_text(text)
    lowered = normalized.lower()
    fields: Dict[str, float | str] = {}
    evidence: Dict[str, Dict[str, str | float]] = {}

    ticker_match = re.search(r"\b[A-Z]{4}\d{1,2}\b", normalized)
    if ticker_match:
        ticker = ticker_match.group(0)
        fields["ticker"] = ticker
        evidence["ticker"] = {
            "value": ticker,
            "confidence": 0.9,
            "source": source,
            "snippet": ticker_match.group(0),
        }

    for field_key, patterns in FIELD_PATTERNS.items():
        for pattern in patterns:
            match = re.search(rf"{pattern}[^\d]{{0,20}}(-?\d+[\d\.]*,?\d*)", lowered)
            if not match:
                continue
            raw, value = extract_number(match.group(0))
            if value is None:
                continue
            confidence = 0.82
            if field_key == "dividendos_anuais" and re.search(r"(3t|9m|trimestre|mensal)", lowered):
                confidence = 0.6
            fields[field_key] = value
            evidence[field_key] = {
                "value": value,
                "confidence": confidence,
                "source": source,
                "snippet": match.group(0).strip(),
            }
            break

    return fields, evidence


def import_excel(file_bytes: bytes) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]]]:
    df = pd.read_excel(io.BytesIO(file_bytes), engine="openpyxl")
    text = df.to_string(index=False)
    fields: Dict[str, float | str] = {}
    evidence: Dict[str, Dict[str, str | float]] = {}
    lowered_columns = {column.lower(): column for column in df.columns}
    for field, synonyms in COLUMN_SYNONYMS.items():
        for synonym in synonyms:
            if synonym in lowered_columns:
                column = lowered_columns[synonym]
                value = df.iloc[0][column]
                if pd.notna(value):
                    fields[field] = value if isinstance(value, str) else float(value)
                    evidence[field] = {
                        "value": fields[field],
                        "confidence": 0.95,
                        "source": "excel_mapped",
                        "snippet": f"{column}: {value}",
                    }
                break
    extracted, extracted_evidence = extract_fields_from_text(text, "excel_regex")
    for key, value in extracted.items():
        fields.setdefault(key, value)
    evidence.update(extracted_evidence)
    return text, fields, evidence


def import_txt(content: str) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]]]:
    fields: Dict[str, float | str] = {}
    evidence: Dict[str, Dict[str, str | float]] = {}
    for line in content.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key_lower = key.strip().lower()
        fields[key_lower] = value.strip()
        evidence[key_lower] = {
            "value": value.strip(),
            "confidence": 0.9,
            "source": "txt_kv",
            "snippet": line.strip(),
        }
    extracted, extracted_evidence = extract_fields_from_text(content, "txt")
    for key, value in extracted.items():
        fields.setdefault(key, value)
    evidence.update(extracted_evidence)
    return content, fields, evidence


def import_pdf(file_bytes: bytes) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]]]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = "\n".join(page.get_text() for page in doc)
    extracted, evidence = extract_fields_from_text(text, "pdf_regex")
    return text, extracted, evidence


def import_image(file_bytes: bytes) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]], str]:
    try:
        import pytesseract
    except ImportError:
        return "", {}, {}, "pytesseract não está instalado. Instale e configure o Tesseract no PATH."

    try:
        image = Image.open(io.BytesIO(file_bytes))
    except Exception:
        return "", {}, {}, "Não foi possível abrir a imagem para OCR."

    try:
        text = pytesseract.image_to_string(image)
    except Exception:
        return "", {}, {}, "OCR indisponível. Verifique a instalação do Tesseract e o PATH."

    extracted, evidence = extract_fields_from_text(text, "ocr_regex")
    return text, extracted, evidence, ""


def detect_file_type(filename: str, file_bytes: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in {".xlsx"}:
        return "xlsx"
    if suffix in {".txt"}:
        return "txt"
    if suffix == ".pdf" or file_bytes.startswith(b"%PDF"):
        return "pdf"
    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        return "image"
    if file_bytes.startswith(b"\x89PNG") or file_bytes.startswith(b"\xff\xd8"):
        return "image"
    if file_bytes[:4] == b"RIFF" and file_bytes[8:12] == b"WEBP":
        return "image"
    return "unknown"
