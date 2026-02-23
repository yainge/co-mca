from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    id: str
    name: str
    default_weight: float


@dataclass(frozen=True)
class Subcriterion:
    id: str
    category_id: str
    name: str
    unit: str
    direction: int
    default_weight: float


DEFAULT_CATEGORIES = [
    Category("1.00", "Market Size", 0.33),
    Category("2.00", "Commercial Fit", 0.33),
    Category("3.00", "Delivery Feasibility", 0.34),
]

DEFAULT_SUBCRITERIA = [
    Subcriterion("1.10", "1.00", "Population", "million", 1, 0.5),
    Subcriterion("1.20", "1.00", "GDP per Capita", "USD", 1, 0.5),
    Subcriterion("2.10", "2.00", "CAC", "USD", 0, 0.5),
    Subcriterion("2.20", "2.00", "Retention", "%", 1, 0.5),
    Subcriterion("3.10", "3.00", "Regulatory Complexity", "index", 0, 0.5),
    Subcriterion("3.20", "3.00", "Partner Availability", "index", 1, 0.5),
]
