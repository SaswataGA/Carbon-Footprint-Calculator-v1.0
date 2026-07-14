"""
models.py
---------
Domain models for the carbon footprint calculator.
"""

from dataclasses import dataclass
from datetime import date

CATEGORIES = ["Transportation", "Home Energy", "Diet"]


@dataclass
class ActivityLogEntry:
    """A single logged activity (a trip, a period of energy use) and its calculated footprint."""
    id: int | None
    date: str
    category: str
    activity_type: str
    quantity: float
    unit: str
    co2e_kg: float
    notes: str = ""

    def __post_init__(self):
        if self.category not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}.")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive.")
        if self.co2e_kg < 0:
            raise ValueError("co2e_kg cannot be negative.")
        try:
            date.fromisoformat(self.date)
        except ValueError as exc:
            raise ValueError(f"Invalid date '{self.date}'. Use YYYY-MM-DD.") from exc


@dataclass
class DietHistoryEntry:
    """
    Records a change in diet type, effective from a given date. An
    append-only history (rather than a single overwritten value) means
    the app can accurately calculate blended diet emissions across a
    period where the user's diet changed partway through.
    """
    id: int | None
    effective_date: str
    diet_type: str

    def __post_init__(self):
        try:
            date.fromisoformat(self.effective_date)
        except ValueError as exc:
            raise ValueError(f"Invalid effective_date '{self.effective_date}'. Use YYYY-MM-DD.") from exc


@dataclass
class ReductionGoal:
    """A user-set target for their annual footprint, in tonnes CO2e."""
    target_tonnes_per_year: float
    set_date: str

    def __post_init__(self):
        if self.target_tonnes_per_year <= 0:
            raise ValueError("target_tonnes_per_year must be positive.")
        try:
            date.fromisoformat(self.set_date)
        except ValueError as exc:
            raise ValueError(f"Invalid set_date '{self.set_date}'. Use YYYY-MM-DD.") from exc
