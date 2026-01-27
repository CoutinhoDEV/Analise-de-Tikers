"""Cálculo de scores e Magic Formula."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from core.validators import safe_divide


def calculate_ev(valor_mercado: Optional[float], divida_liquida: Optional[float], caixa: Optional[float]) -> Optional[float]:
    if valor_mercado is None:
        return None
    divida = divida_liquida or 0.0
    caixa_val = caixa or 0.0
    return valor_mercado + divida - caixa_val


def calculate_earnings_yield(ebit: Optional[float], ev: Optional[float]) -> Optional[float]:
    return safe_divide(ebit, ev)


def calculate_roic(ebit: Optional[float], capital_investido: Optional[float]) -> Optional[float]:
    return safe_divide(ebit, capital_investido)


def _rank_desc(values: List[Tuple[str, Optional[float]]]) -> Dict[str, int]:
    scored = [(key, value) for key, value in values if value is not None]
    scored.sort(key=lambda item: item[1], reverse=True)
    rank_map: Dict[str, int] = {}
    for idx, (key, _) in enumerate(scored, start=1):
        rank_map[key] = idx
    return rank_map


def _rank_to_score(rank_sum: int, total_items: int) -> int:
    if total_items <= 0:
        return 0
    percentile = rank_sum / (2 * total_items)
    if percentile <= 0.2:
        return 3
    if percentile <= 0.4:
        return 2
    if percentile <= 0.6:
        return 1
    return 0


def magic_formula_scores(rows: List[Dict[str, Optional[float]]]) -> Dict[str, Dict[str, Optional[float]]]:
    earnings_list: List[Tuple[str, Optional[float]]] = []
    roic_list: List[Tuple[str, Optional[float]]] = []
    for row in rows:
        key = row.get("ticker") or row.get("id") or ""
        earnings_list.append((key, row.get("earnings_yield")))
        roic_list.append((key, row.get("roic")))

    rank_ey = _rank_desc(earnings_list)
    rank_roic = _rank_desc(roic_list)

    results: Dict[str, Dict[str, Optional[float]]] = {}
    total_items = max(len(rank_ey), len(rank_roic))
    for key in {k for k, _ in earnings_list}:
        ey_rank = rank_ey.get(key)
        roic_rank = rank_roic.get(key)
        if ey_rank is None or roic_rank is None:
            results[key] = {
                "earnings_yield": None,
                "roic": None,
                "magic_score": None,
            }
            continue
        rank_sum = ey_rank + roic_rank
        magic_score = _rank_to_score(rank_sum, total_items)
        results[key] = {
            "earnings_yield_rank": ey_rank,
            "roic_rank": roic_rank,
            "rank_sum": rank_sum,
            "magic_score": magic_score,
        }
    return results


def total_score(subscores: Dict[str, Optional[float]]) -> Optional[float]:
    values = [value for value in subscores.values() if value is not None]
    if not values:
        return None
    return round(sum(values) / len(values), 2)
