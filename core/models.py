"""Modelos de dados principais."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Asset:
    ticker: str
    name: str
    sector: str
    subsector: str
    segment: str
    asset_class: str


@dataclass
class Analysis:
    asset_id: int
    timestamp: datetime
    parameters_json: str
    notes: str
    version: str


@dataclass
class Metric:
    analysis_id: int
    metric_key: str
    metric_value: Optional[float]
    unit: str
    source: str
