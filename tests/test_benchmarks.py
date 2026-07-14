"""
Unit tests for src/benchmarks.py

Expected values verified by hand-computation before writing assertions.
"""

import unittest
from src.benchmarks import annualize, compare_to_benchmark, generate_recommendations


class TestAnnualize(unittest.TestCase):

    def test_annualize_from_period(self):
        # 117.6 kg over 10 days -> 11.76 kg/day * 365 = 4292.4 kg = 4.29 tonnes
        result = annualize(117.6, 10)
        self.assertEqual(result, 4.29)

    def test_annualize_full_year_equals_itself(self):
        # 4700 kg over 365 days should annualize back to ~4.7 tonnes
        result = annualize(4700, 365)
        self.assertEqual(result, 4.7)

    def test_zero_days_raises(self):
        with self.assertRaises(ValueError):
            annualize(100, 0)

    def test_negative_days_raises(self):
        with self.assertRaises(ValueError):
            annualize(100, -5)


class TestCompareToBenchmark(unittest.TestCase):

    def test_above_benchmark(self):
        result = compare_to_benchmark(6.0, 4.7)
        self.assertEqual(result["difference_tonnes"], 1.3)
        self.assertIn("ABOVE", result["comparison_text"])

    def test_below_benchmark(self):
        result = compare_to_benchmark(3.0, 4.7)
        self.assertLess(result["difference_tonnes"], 0)
        self.assertIn("BELOW", result["comparison_text"])

    def test_percent_difference_calculation(self):
        # 6.0 vs 4.7 -> diff 1.3, percent = 1.3/4.7*100 = 27.659...
        result = compare_to_benchmark(6.0, 4.7)
        self.assertAlmostEqual(result["percent_difference"], 27.7, places=1)

    def test_zero_benchmark_raises(self):
        with self.assertRaises(ValueError):
            compare_to_benchmark(5.0, 0)


class TestGenerateRecommendations(unittest.TestCase):

    def test_no_data_returns_prompt_to_log_activities(self):
        recs = generate_recommendations({"Transportation": 0, "Home Energy": 0, "Diet": 0})
        self.assertEqual(len(recs), 1)
        self.assertIn("Log some activities", recs[0])

    def test_top_category_mentioned_first(self):
        recs = generate_recommendations({"Transportation": 10, "Home Energy": 100, "Diet": 5})
        self.assertIn("home energy", recs[0].lower())

    def test_secondary_categories_included_if_nonzero(self):
        recs = generate_recommendations({"Transportation": 10, "Home Energy": 100, "Diet": 5})
        self.assertEqual(len(recs), 3)  # top tip + 2 secondary mentions

    def test_zero_value_categories_excluded_from_secondary_list(self):
        recs = generate_recommendations({"Transportation": 10, "Home Energy": 100, "Diet": 0})
        self.assertEqual(len(recs), 2)  # top tip + 1 secondary (Diet excluded, it's zero)


if __name__ == "__main__":
    unittest.main()
