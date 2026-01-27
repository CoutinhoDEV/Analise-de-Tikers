"""Lógica de comparação com pares."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean, median
from typing import Dict, Iterable, List, Optional


@dataclass
class PeerStats:
    median: Optional[float]
    p25: Optional[float]
    p75: Optional[float]
    mean: Optional[float]


def _percentile(values: List[float], pct: float) -> Optional[float]:
    if not values:
        return None
    values = sorted(values)
    k = (len(values) - 1) * pct
    f = int(k)
    c = min(f + 1, len(values) - 1)
    if f == c:
        return values[int(k)]
    return values[f] + (values[c] - values[f]) * (k - f)


def compute_stats(values: Iterable[Optional[float]]) -> PeerStats:
    numeric = [value for value in values if value is not None]
    if not numeric:
        return PeerStats(None, None, None, None)
    return PeerStats(
        median=median(numeric),
        p25=_percentile(numeric, 0.25),
        p75=_percentile(numeric, 0.75),
        mean=mean(numeric),
    )


def select_peer_group(
    items: List[Dict[str, str]],
    sector: str,
    subsector: str,
) -> List[Dict[str, str]]:
    candidates = [item for item in items if item.get("sector") == sector and item.get("subsector") == subsector]
    if len(candidates) >= 3:
        return candidates
    return [item for item in items if item.get("sector") == sector]
