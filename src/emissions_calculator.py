"""
emissions_calculator.py
------------------------
Pure functions for converting logged activities into CO2e figures, and
for summarizing a footprint across a date range - including correctly
blending diet emissions across a period where the user's diet changed
partway through (using the append-only diet history, not a single
overwritten value).
"""

from datetime import date, timedelta


def calculate_transport_emissions(activity_type: str, quantity_km: float, transport_factors: dict) -> float:
    """Return kg CO2e for a transportation activity."""
    if activity_type not in transport_factors:
        raise ValueError(f"Unknown transport activity type: '{activity_type}'.")
    if quantity_km <= 0:
        raise ValueError("quantity_km must be positive.")
    return round(quantity_km * transport_factors[activity_type], 2)


def calculate_electricity_emissions(quantity_kwh: float, grid_kg_per_kwh: float) -> float:
    """Return kg CO2e for a quantity of electricity used, given a grid intensity factor."""
    if quantity_kwh <= 0:
        raise ValueError("quantity_kwh must be positive.")
    return round(quantity_kwh * grid_kg_per_kwh, 2)


def calculate_natural_gas_emissions(quantity_kwh: float, gas_factor_kg_per_kwh: float) -> float:
    """Return kg CO2e for a quantity of natural gas used (in kWh-equivalent)."""
    if quantity_kwh <= 0:
        raise ValueError("quantity_kwh must be positive.")
    return round(quantity_kwh * gas_factor_kg_per_kwh, 2)


def get_diet_type_for_date(diet_history: list, target_date: date) -> str | None:
    """
    Return the diet type in effect on target_date: the most recent
    diet_history entry with effective_date <= target_date. Returns None
    if no diet was recorded on or before that date (unknown, not zero).
    """
    applicable = [d for d in diet_history if date.fromisoformat(d.effective_date) <= target_date]
    if not applicable:
        return None
    latest = max(applicable, key=lambda d: d.effective_date)
    return latest.diet_type


def calculate_diet_emissions_for_period(diet_history: list, start_date: date, end_date: date,
                                          diet_factors: dict) -> dict:
    """
    Sum diet emissions across every day in [start_date, end_date],
    using whichever diet was in effect on each individual day. This
    correctly handles a diet change partway through the period, rather
    than applying one diet type to the whole range.

    Returns {"co2e_kg": float, "days_with_data": int, "days_without_data": int}.
    """
    if start_date > end_date:
        raise ValueError("start_date must not be after end_date.")

    total_kg = 0.0
    days_with_data = 0
    days_without_data = 0

    current_day = start_date
    while current_day <= end_date:
        diet_type = get_diet_type_for_date(diet_history, current_day)
        if diet_type and diet_type in diet_factors:
            total_kg += diet_factors[diet_type]
            days_with_data += 1
        else:
            days_without_data += 1
        current_day += timedelta(days=1)

    return {
        "co2e_kg": round(total_kg, 2),
        "days_with_data": days_with_data,
        "days_without_data": days_without_data,
    }


def summarize_footprint(activities: list, diet_history: list, start_date: date, end_date: date,
                          diet_factors: dict) -> dict:
    """
    Build a full footprint summary for [start_date, end_date]: totals by
    category plus a grand total, combining logged activities
    (transport/home energy) with calculated diet emissions.
    """
    by_category = {"Transportation": 0.0, "Home Energy": 0.0, "Diet": 0.0}

    for activity in activities:
        activity_date = date.fromisoformat(activity.date)
        if start_date <= activity_date <= end_date:
            by_category[activity.category] += activity.co2e_kg

    diet_result = calculate_diet_emissions_for_period(diet_history, start_date, end_date, diet_factors)
    by_category["Diet"] += diet_result["co2e_kg"]

    total_kg = sum(by_category.values())

    return {
        "by_category_kg": {k: round(v, 2) for k, v in by_category.items()},
        "total_kg": round(total_kg, 2),
        "total_tonnes": round(total_kg / 1000, 3),
        "diet_days_without_data": diet_result["days_without_data"],
    }
