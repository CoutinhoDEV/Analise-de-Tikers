"""Modelos de valuation."""

from __future__ import annotations

import math
from typing import Optional

from core.validators import safe_divide


def graham_price(lpa: Optional[float], vpa: Optional[float]) -> Optional[float]:
    if lpa is None or vpa is None or lpa <= 0 or vpa <= 0:
        return None
    return math.sqrt(22.5 * lpa * vpa)


def bazin_price(dividendos_anuais: Optional[float], yield_desejado: float = 0.06) -> Optional[float]:
    if dividendos_anuais is None or yield_desejado <= 0:
        return None
    return dividendos_anuais / yield_desejado


def projected_ceiling_price(
    d1: Optional[float],
    tmr: Optional[float],
    margem_seguranca: Optional[float] = None,
) -> Optional[float]:
    preco = safe_divide(d1, tmr)
    if preco is None:
        return None
    if margem_seguranca is not None:
        return preco * (1 - margem_seguranca)
    return preco
