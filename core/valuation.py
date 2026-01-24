"""Modelos de valuation e métricas financeiras."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.validators import safe_divide


@dataclass
class MagicFormulaResult:
    earnings_yield: Optional[float]
    roic: Optional[float]


def graham_price(lpa: Optional[float], vpa: Optional[float]) -> Optional[float]:
    if lpa is None or vpa is None or lpa <= 0 or vpa <= 0:
        return None
    return (22.5 * lpa * vpa) ** 0.5


def bazin_price(dividendos_anuais: Optional[float], yield_desejado: float = 0.06) -> Optional[float]:
    if dividendos_anuais is None or yield_desejado <= 0:
        return None
    return dividendos_anuais / yield_desejado


def projected_ceiling_price(
    d1: Optional[float],
    tmr: float,
    margem_seguranca: float = 0.0,
) -> Optional[float]:
    if d1 is None or tmr <= 0:
        return None
    teto = d1 / tmr
    if margem_seguranca > 0:
        teto *= (1 - margem_seguranca)
    return teto


def magic_formula_metrics(
    ebit: Optional[float],
    ev: Optional[float],
    capital_investido: Optional[float],
) -> MagicFormulaResult:
    earnings_yield = safe_divide(ebit, ev)
    roic = safe_divide(ebit, capital_investido)
    return MagicFormulaResult(earnings_yield=earnings_yield, roic=roic)
