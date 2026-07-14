"""
Unit tests for src/emissions_calculator.py

Expected values were verified by actually running these functions
against this exact data before writing the assertions (see build
notes) - not hand-guessed.
"""

import unittest
from datetime import date
from src.models import DietHistoryEntry, ActivityLogEntry
from src.emissions_calculator import (
    calculate_transport_emissions, calculate_electricity_emissions,
    calculate_natural_gas_emissions, get_diet_type_for_date,
    calculate_diet_emissions_for_period, summarize_footprint,
)

TRANSPORT_FACTORS = {"Medium Car (Petrol)": 0.19, "Train": 0.035}
DIET_FACTORS = {"High Meat-Eater (100g+/day)": 7.19, "Vegetarian": 3.81}


class TestTransportEmissions(unittest.TestCase):

    def test_correct_calculation(self):
        self.assertEqual(calculate_transport_emissions("Medium Car (Petrol)", 50, TRANSPORT_FACTORS), 9.5)

    def test_unknown_activity_type_raises(self):
        with self.assertRaises(ValueError):
            calculate_transport_emissions("Rocket Ship", 50, TRANSPORT_FACTORS)

    def test_zero_distance_raises(self):
        with self.assertRaises(ValueError):
            calculate_transport_emissions("Medium Car (Petrol)", 0, TRANSPORT_FACTORS)


class TestEnergyEmissions(unittest.TestCase):

    def test_electricity_calculation(self):
        self.assertEqual(calculate_electricity_emissions(300, 0.177), 53.1)

    def test_natural_gas_calculation(self):
        self.assertEqual(calculate_natural_gas_emissions(100, 0.183), 18.3)

    def test_zero_quantity_raises(self):
        with self.assertRaises(ValueError):
            calculate_electricity_emissions(0, 0.177)


class TestDietTypeForDate(unittest.TestCase):

    def setUp(self):
        self.history = [
            DietHistoryEntry(id=1, effective_date="2026-07-01", diet_type="High Meat-Eater (100g+/day)"),
            DietHistoryEntry(id=2, effective_date="2026-07-06", diet_type="Vegetarian"),
        ]

    def test_date_before_any_history_returns_none(self):
        self.assertIsNone(get_diet_type_for_date(self.history, date(2026, 6, 25)))

    def test_date_on_first_effective_date(self):
        self.assertEqual(get_diet_type_for_date(self.history, date(2026, 7, 1)), "High Meat-Eater (100g+/day)")

    def test_date_between_changes_uses_earlier_diet(self):
        self.assertEqual(get_diet_type_for_date(self.history, date(2026, 7, 5)), "High Meat-Eater (100g+/day)")

    def test_date_on_change_day_uses_new_diet(self):
        self.assertEqual(get_diet_type_for_date(self.history, date(2026, 7, 6)), "Vegetarian")

    def test_date_after_change(self):
        self.assertEqual(get_diet_type_for_date(self.history, date(2026, 7, 15)), "Vegetarian")


class TestDietEmissionsForPeriod(unittest.TestCase):

    def setUp(self):
        self.history = [
            DietHistoryEntry(id=1, effective_date="2026-07-01", diet_type="High Meat-Eater (100g+/day)"),
            DietHistoryEntry(id=2, effective_date="2026-07-06", diet_type="Vegetarian"),
        ]

    def test_blended_period_across_diet_change(self):
        # 7/1-7/10 (10 days): 5 days High-Meat (7/1-7/5) + 5 days Vegetarian (7/6-7/10)
        result = calculate_diet_emissions_for_period(
            self.history, date(2026, 7, 1), date(2026, 7, 10), DIET_FACTORS
        )
        self.assertEqual(result["co2e_kg"], 55.0)  # 5*7.19 + 5*3.81
        self.assertEqual(result["days_with_data"], 10)
        self.assertEqual(result["days_without_data"], 0)

    def test_period_entirely_before_any_history(self):
        result = calculate_diet_emissions_for_period(
            self.history, date(2026, 6, 25), date(2026, 6, 30), DIET_FACTORS
        )
        self.assertEqual(result["co2e_kg"], 0.0)
        self.assertEqual(result["days_without_data"], 6)

    def test_start_after_end_raises(self):
        with self.assertRaises(ValueError):
            calculate_diet_emissions_for_period(
                self.history, date(2026, 7, 10), date(2026, 7, 1), DIET_FACTORS
            )


class TestSummarizeFootprint(unittest.TestCase):

    def test_full_summary_combines_activities_and_diet(self):
        history = [DietHistoryEntry(id=1, effective_date="2026-07-01", diet_type="High Meat-Eater (100g+/day)"),
                   DietHistoryEntry(id=2, effective_date="2026-07-06", diet_type="Vegetarian")]
        activities = [
            ActivityLogEntry(id=1, date="2026-07-03", category="Transportation",
                             activity_type="Medium Car (Petrol)", quantity=50, unit="km", co2e_kg=9.5),
            ActivityLogEntry(id=2, date="2026-07-08", category="Home Energy",
                             activity_type="Electricity", quantity=300, unit="kWh", co2e_kg=53.1),
        ]
        summary = summarize_footprint(activities, history, date(2026, 7, 1), date(2026, 7, 10), DIET_FACTORS)

        self.assertEqual(summary["by_category_kg"]["Transportation"], 9.5)
        self.assertEqual(summary["by_category_kg"]["Home Energy"], 53.1)
        self.assertEqual(summary["by_category_kg"]["Diet"], 55.0)
        self.assertEqual(summary["total_kg"], 117.6)
        self.assertEqual(summary["total_tonnes"], 0.118)

    def test_activities_outside_range_excluded(self):
        activities = [
            ActivityLogEntry(id=1, date="2026-01-01", category="Transportation",
                             activity_type="Medium Car (Petrol)", quantity=50, unit="km", co2e_kg=9.5),
        ]
        summary = summarize_footprint(activities, [], date(2026, 7, 1), date(2026, 7, 10), DIET_FACTORS)
        self.assertEqual(summary["by_category_kg"]["Transportation"], 0.0)


if __name__ == "__main__":
    unittest.main()
