"""Lógica de comparação por pares."""

from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np
import pandas as pd


def peer_group_filter(df: pd.DataFrame, sector: str, subsector: str) -> pd.DataFrame:
    subset = df[(df["sector"] == sector) & (df["subsector"] == subsector)]
    if subset.shape[0] < 3:
        subset = df[df["sector"] == sector]
    return subset


def peer_statistics(values: List[float]) -> Dict[str, Optional[float]]:
    if not values:
        return {"median": None, "p25": None, "p75": None, "mean": None}
    array = np.array(values, dtype=float)
    return {
        "median": float(np.nanmedian(array)),
        "p25": float(np.nanpercentile(array, 25)),
        "p75": float(np.nanpercentile(array, 75)),
        "mean": float(np.nanmean(array)),
    }


def flag_outlier(value: Optional[float], p25: Optional[float], p75: Optional[float]) -> bool:
    if value is None or p25 is None or p75 is None:
        return False
    iqr = p75 - p25
    return value < p25 - 1.5 * iqr or value > p75 + 1.5 * iqr
