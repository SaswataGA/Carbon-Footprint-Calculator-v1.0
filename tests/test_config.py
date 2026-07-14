"""
Unit tests for src/config.py

Includes a regression test for a real bug found during manual CLI
testing: "_comment" documentation keys nested inside category
dictionaries (transport_kg_per_km, etc.) were leaking into the parsed
factors as if they were real options, corrupting CLI menu numbering.
"""

import unittest
import json
import tempfile
import os
from src.config import load_emission_factors, _strip_comments


class TestStripComments(unittest.TestCase):

    def test_removes_top_level_comment(self):
        result = _strip_comments({"_comment": "docs", "real_key": 1})
        self.assertNotIn("_comment", result)
        self.assertEqual(result["real_key"], 1)

    def test_removes_nested_comment(self):
        result = _strip_comments({
            "transport_kg_per_km": {"_comment": "docs", "Car": 0.19}
        })
        self.assertNotIn("_comment", result["transport_kg_per_km"])
        self.assertEqual(result["transport_kg_per_km"]["Car"], 0.19)

    def test_removes_comments_at_multiple_levels_simultaneously(self):
        result = _strip_comments({
            "_comment": "top",
            "category_a": {"_comment": "nested a", "X": 1},
            "category_b": {"_comment": "nested b", "Y": 2},
        })
        self.assertNotIn("_comment", result)
        self.assertNotIn("_comment", result["category_a"])
        self.assertNotIn("_comment", result["category_b"])

    def test_non_dict_values_passed_through_unchanged(self):
        self.assertEqual(_strip_comments(0.183), 0.183)
        self.assertEqual(_strip_comments("Vegetarian"), "Vegetarian")


class TestLoadEmissionFactors(unittest.TestCase):

    def test_real_config_file_has_no_leaked_comment_keys_anywhere(self):
        """
        This is the actual regression test: load the REAL shipped
        emission_factors.json and confirm no "_comment" key survives
        at ANY level - this is exactly what would corrupt CLI menus.
        """
        factors = load_emission_factors()
        self.assertNotIn("_comment", factors)
        for category_name, category_dict in factors.items():
            if isinstance(category_dict, dict):
                self.assertNotIn(
                    "_comment", category_dict,
                    f"'_comment' leaked into '{category_name}' - would appear as a fake menu option!"
                )

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_emission_factors(path="/nonexistent/path.json")

    def test_expected_top_level_categories_present(self):
        factors = load_emission_factors()
        for expected_key in ["transport_kg_per_km", "electricity_grid_kg_per_kwh",
                              "natural_gas_kg_per_kwh", "diet_kg_per_day", "benchmarks_tonnes_per_year"]:
            self.assertIn(expected_key, factors)


if __name__ == "__main__":
    unittest.main()
