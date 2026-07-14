"""Unit tests for src/models.py"""

import unittest
from src.models import ActivityLogEntry, DietHistoryEntry, ReductionGoal


class TestActivityLogEntry(unittest.TestCase):

    def test_valid_entry(self):
        e = ActivityLogEntry(id=None, date="2026-07-10", category="Transportation",
                              activity_type="Medium Car (Petrol)", quantity=50, unit="km", co2e_kg=9.5)
        self.assertEqual(e.co2e_kg, 9.5)

    def test_invalid_category_raises(self):
        with self.assertRaises(ValueError):
            ActivityLogEntry(id=None, date="2026-07-10", category="Shopping",
                             activity_type="X", quantity=1, unit="km", co2e_kg=1)

    def test_zero_quantity_raises(self):
        with self.assertRaises(ValueError):
            ActivityLogEntry(id=None, date="2026-07-10", category="Transportation",
                             activity_type="X", quantity=0, unit="km", co2e_kg=1)

    def test_negative_co2e_raises(self):
        with self.assertRaises(ValueError):
            ActivityLogEntry(id=None, date="2026-07-10", category="Transportation",
                             activity_type="X", quantity=1, unit="km", co2e_kg=-1)

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            ActivityLogEntry(id=None, date="not-a-date", category="Transportation",
                             activity_type="X", quantity=1, unit="km", co2e_kg=1)


class TestDietHistoryEntry(unittest.TestCase):

    def test_valid_entry(self):
        e = DietHistoryEntry(id=None, effective_date="2026-07-10", diet_type="Vegetarian")
        self.assertEqual(e.diet_type, "Vegetarian")

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            DietHistoryEntry(id=None, effective_date="bad-date", diet_type="Vegetarian")


class TestReductionGoal(unittest.TestCase):

    def test_valid_goal(self):
        g = ReductionGoal(target_tonnes_per_year=4.0, set_date="2026-07-10")
        self.assertEqual(g.target_tonnes_per_year, 4.0)

    def test_zero_target_raises(self):
        with self.assertRaises(ValueError):
            ReductionGoal(target_tonnes_per_year=0, set_date="2026-07-10")

    def test_negative_target_raises(self):
        with self.assertRaises(ValueError):
            ReductionGoal(target_tonnes_per_year=-1, set_date="2026-07-10")


if __name__ == "__main__":
    unittest.main()
