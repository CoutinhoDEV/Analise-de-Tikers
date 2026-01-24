"""Validação de entradas e tratamento de valores."""

from __future__ import annotations

from typing import Optional


def safe_divide(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    if numerator is None or denominator in (None, 0):
        return None
    return numerator / denominator


def to_float(value: Optional[str]) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        normalized = str(value).replace(".", "").replace(",", ".")
        return float(normalized)
    except ValueError:
        return None
