"""Sistema de pontuação e componentes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

from core.validators import safe_divide


@dataclass
class ScoreResult:
    valuation: float
    quality: float
    magic_formula: float
    total: float


def normalize_score(value: float, min_value: float, max_value: float) -> float:
    if max_value <= min_value:
        return 0.0
    normalized = (value - min_value) / (max_value - min_value)
    return max(0.0, min(1.0, normalized)) * 10


def valuation_subscore(graham: Optional[float], bazin: Optional[float], projetivo: Optional[float]) -> float:
    available = [v for v in (graham, bazin, projetivo) if v is not None]
    if not available:
        return 0.0
    average = sum(available) / len(available)
    return normalize_score(average, min_value=0, max_value=max(available))


def quality_subscore(
    margem_ebit: Optional[float],
    roic: Optional[float],
    roe: Optional[float],
    divida_liquida_ebitda: Optional[float],
) -> float:
    score = 0.0
    count = 0
    for metric in (margem_ebit, roic, roe):
        if metric is not None:
            score += normalize_score(metric, 0, metric * 2)
            count += 1
    if divida_liquida_ebitda is not None:
        score += normalize_score(3 - divida_liquida_ebitda, 0, 3)
        count += 1
    return score / count if count else 0.0


def magic_formula_score(rank_sum: Optional[int], total_peers: Optional[int]) -> float:
    if rank_sum is None or total_peers in (None, 0):
        return 0.0
    percentile = 1 - safe_divide(rank_sum, total_peers * 2)
    if percentile is None:
        return 0.0
    if percentile >= 0.8:
        return 10.0
    if percentile >= 0.6:
        return 8.0
    if percentile >= 0.4:
        return 6.0
    if percentile >= 0.2:
        return 4.0
    return 2.0


def _rank_desc(values: Iterable[Tuple[str, float]]) -> Dict[str, int]:
    sorted_values = sorted(values, key=lambda item: item[1], reverse=True)
    return {item_id: index + 1 for index, (item_id, _) in enumerate(sorted_values)}


def magic_formula_rank_sum(
    items: List[Dict[str, Optional[float]]],
    current_id: str,
    ey_key: str = "Earnings Yield",
    roic_key: str = "ROIC",
) -> Tuple[Optional[int], int]:
    filtered = [
        (item["id"], item[ey_key], item[roic_key])
        for item in items
        if item.get(ey_key) is not None and item.get(roic_key) is not None
    ]
    if not filtered:
        return None, 0

    ey_ranks = _rank_desc([(item_id, ey) for item_id, ey, _ in filtered if ey is not None])
    roic_ranks = _rank_desc([(item_id, roic) for item_id, _, roic in filtered if roic is not None])
    if current_id not in ey_ranks or current_id not in roic_ranks:
        return None, len(filtered)

    rank_sum = ey_ranks[current_id] + roic_ranks[current_id]
    return rank_sum, len(filtered)


def total_score(valuation: float, quality: float, magic_formula: float) -> float:
    return round((valuation * 0.4 + quality * 0.4 + magic_formula * 0.2), 2)


def build_score_result(valuation: float, quality: float, magic_formula: float) -> ScoreResult:
    total = total_score(valuation, quality, magic_formula)
    return ScoreResult(valuation=valuation, quality=quality, magic_formula=magic_formula, total=total)
