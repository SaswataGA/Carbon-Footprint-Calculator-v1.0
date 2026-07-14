"""Unit tests for src/database.py"""

import unittest
from src.database import Database
from src.models import ActivityLogEntry, DietHistoryEntry, ReductionGoal


def make_activity(activity_date="2026-07-10", category="Transportation"):
    return ActivityLogEntry(id=None, date=activity_date, category=category,
                             activity_type="Medium Car (Petrol)", quantity=50,
                             unit="km", co2e_kg=9.5)


class TestActivities(unittest.TestCase):

    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_and_get_all_activities(self):
        self.db.add_activity(make_activity())
        activities = self.db.get_all_activities()
        self.assertEqual(len(activities), 1)

    def test_get_activities_in_range(self):
        self.db.add_activity(make_activity(activity_date="2026-07-05"))
        self.db.add_activity(make_activity(activity_date="2026-01-01"))
        results = self.db.get_activities_in_range("2026-07-01", "2026-07-31")
        self.assertEqual(len(results), 1)

    def test_delete_activity(self):
        new_id = self.db.add_activity(make_activity())
        self.assertTrue(self.db.delete_activity(new_id))
        self.assertEqual(len(self.db.get_all_activities()), 0)

    def test_delete_nonexistent_activity_returns_false(self):
        self.assertFalse(self.db.delete_activity(9999))


class TestDietHistory(unittest.TestCase):

    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_and_get_diet_history(self):
        self.db.add_diet_entry(DietHistoryEntry(id=None, effective_date="2026-07-01", diet_type="Vegetarian"))
        history = self.db.get_all_diet_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].diet_type, "Vegetarian")

    def test_same_effective_date_updates_not_duplicates(self):
        self.db.add_diet_entry(DietHistoryEntry(id=None, effective_date="2026-07-01", diet_type="Vegetarian"))
        self.db.add_diet_entry(DietHistoryEntry(id=None, effective_date="2026-07-01", diet_type="Vegan"))
        history = self.db.get_all_diet_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].diet_type, "Vegan")

    def test_history_ordered_by_effective_date(self):
        self.db.add_diet_entry(DietHistoryEntry(id=None, effective_date="2026-07-06", diet_type="Vegetarian"))
        self.db.add_diet_entry(DietHistoryEntry(id=None, effective_date="2026-07-01", diet_type="High Meat-Eater"))
        history = self.db.get_all_diet_history()
        self.assertEqual(history[0].effective_date, "2026-07-01")
        self.assertEqual(history[1].effective_date, "2026-07-06")


class TestReductionGoal(unittest.TestCase):

    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_no_goal_initially(self):
        self.assertIsNone(self.db.get_goal())

    def test_set_and_get_goal(self):
        self.db.set_goal(ReductionGoal(target_tonnes_per_year=4.0, set_date="2026-07-10"))
        goal = self.db.get_goal()
        self.assertEqual(goal.target_tonnes_per_year, 4.0)

    def test_setting_goal_again_updates_not_duplicates(self):
        self.db.set_goal(ReductionGoal(target_tonnes_per_year=4.0, set_date="2026-07-10"))
        self.db.set_goal(ReductionGoal(target_tonnes_per_year=3.0, set_date="2026-08-01"))
        goal = self.db.get_goal()
        self.assertEqual(goal.target_tonnes_per_year, 3.0)
        self.assertEqual(goal.set_date, "2026-08-01")


if __name__ == "__main__":
    unittest.main()
