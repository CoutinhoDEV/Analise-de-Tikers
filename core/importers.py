"""Importação de dados a partir de Excel, TXT e PDF."""

from __future__ import annotations

from typing import Dict, Tuple

import pandas as pd
import fitz

from core.validators import to_float


def import_excel(file_bytes: bytes) -> pd.DataFrame:
    return pd.read_excel(file_bytes, engine="openpyxl")


def map_excel_row(df: pd.DataFrame, mapping: Dict[str, str], row_index: int = 0) -> Dict[str, str]:
    row = df.iloc[row_index]
    data: Dict[str, str] = {}
    for field, column in mapping.items():
        if column in df.columns:
            data[field] = str(row[column]) if pd.notna(row[column]) else ""
    return data


def import_txt(content: str) -> Dict[str, str]:
    data: Dict[str, str] = {}
    for line in content.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip().lower()] = value.strip()
    return data


def import_pdf(file_bytes: bytes) -> Tuple[str, Dict[str, float]]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = "\n".join(page.get_text() for page in doc)
    extracted: Dict[str, float] = {}
    for token in ["lpa", "vpa", "dividendos", "ebit", "ebitda", "valor de mercado"]:
        if token in text.lower():
            extracted[token] = None
    return text, extracted


def parse_numeric_fields(raw: Dict[str, str]) -> Dict[str, float | None]:
    return {key: to_float(value) for key, value in raw.items()}
