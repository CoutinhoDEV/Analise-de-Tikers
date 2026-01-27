"""Importação de dados a partir de Excel, TXT, PDF e imagens."""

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
    "ticker": [r"\b[A-Z]{4}\d{1,2}\b"],
    "preco": [r"pre[çc]o", r"cota[çc][aã]o"],
    "lpa": [r"lpa", r"lucro\s+por\s+a[çc][aã]o", r"lucro\s+l[ií]quido\s+por\s+a[çc][aã]o"],
    "vpa": [r"vpa", r"valor\s+patrimonial\s+por\s+a[çc][aã]o"],
    "roe": [r"roe"],
    "dividendos": [r"dividendos", r"jcp"],
    "indice_basileia": [r"[íi]ndice\s+de\s+basileia", r"[íi]ndice\s+de\s+basil[eé]ia"],
    "imobilizacao": [r"imobiliza[çc][aã]o"],
    "patrimonio_liquido": [r"patrim[oô]nio\s+l[ií]quido", r"\bpl\b"],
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
        if field_key == "ticker":
            continue
        for pattern in patterns:
            match = re.search(rf"{pattern}[^\d]{{0,20}}(-?\d+[\d\.]*,?\d*)", lowered)
            if match:
                raw, value = extract_number(match.group(0))
                if value is None:
                    continue
                confidence = 0.85
                if field_key == "dividendos" and re.search(r"(3t|9m|trimestre|mensal)", lowered):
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


def import_excel(file_bytes: bytes) -> pd.DataFrame:
    return pd.read_excel(file_bytes, engine="openpyxl")


def detect_file_type(filename: str, file_bytes: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".xlsx":
        return "xlsx"
    if suffix == ".txt":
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


def map_excel_row(df: pd.DataFrame, mapping: Dict[str, str], row_index: int = 0) -> Dict[str, str]:
    row = df.iloc[row_index]
    data: Dict[str, str] = {}
    for field, column in mapping.items():
        if column in df.columns:
            data[field] = str(row[column]) if pd.notna(row[column]) else ""
    return data


def import_txt(content: str) -> Tuple[Dict[str, str], Dict[str, Dict[str, str | float]]]:
    data: Dict[str, str] = {}
    evidence: Dict[str, Dict[str, str | float]] = {}
    for line in content.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip().lower()] = value.strip()
    extracted, extracted_evidence = extract_fields_from_text(content, "txt")
    evidence.update(extracted_evidence)
    data.update({k: str(v) for k, v in extracted.items()})
    return data, evidence


def import_pdf(file_bytes: bytes) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]]]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = "\n".join(page.get_text() for page in doc)
    extracted, evidence = extract_fields_from_text(text, "pdf")
    return text, extracted, evidence


def import_image(file_bytes: bytes) -> Tuple[str, Dict[str, float | str], Dict[str, Dict[str, str | float]], str]:
    try:
        import pytesseract
    except ImportError:
        return "", {}, {}, "pytesseract não está instalado."

    try:
        image = Image.open(io.BytesIO(file_bytes))
    except Exception:
        return "", {}, {}, "Não foi possível abrir a imagem para OCR."

    try:
        text = pytesseract.image_to_string(image)
    except Exception:
        return "", {}, {}, "OCR indisponível. Verifique a instalação do Tesseract e o PATH."

    extracted, evidence = extract_fields_from_text(text, "image")
    return text, extracted, evidence, ""


def parse_numeric_fields(raw: Dict[str, str]) -> Dict[str, float | None]:
    return {key: to_float(value) for key, value in raw.items()}
