"""Unit tests for src/validators.py"""

import unittest
from src.validators import is_valid_date, is_positive_number, is_valid_choice_number, choice_from_number

SAMPLE_OPTIONS = ["Alpha", "Beta", "Gamma"]


class TestValidators(unittest.TestCase):

    def test_valid_date(self):
        self.assertTrue(is_valid_date("2026-07-10"))

    def test_invalid_date(self):
        self.assertFalse(is_valid_date("10/07/2026"))

    def test_positive_number(self):
        self.assertTrue(is_positive_number("5.5"))

    def test_zero_is_not_positive(self):
        self.assertFalse(is_positive_number("0"))

    def test_negative_is_not_positive(self):
        self.assertFalse(is_positive_number("-1"))

    def test_non_numeric_is_not_positive(self):
        self.assertFalse(is_positive_number("abc"))

    def test_valid_choice_number_in_range(self):
        self.assertTrue(is_valid_choice_number("1", SAMPLE_OPTIONS))
        self.assertTrue(is_valid_choice_number("3", SAMPLE_OPTIONS))

    def test_invalid_choice_number_zero(self):
        self.assertFalse(is_valid_choice_number("0", SAMPLE_OPTIONS))

    def test_invalid_choice_number_too_high(self):
        self.assertFalse(is_valid_choice_number("4", SAMPLE_OPTIONS))

    def test_invalid_choice_number_non_numeric(self):
        self.assertFalse(is_valid_choice_number("abc", SAMPLE_OPTIONS))

    def test_choice_from_number(self):
        self.assertEqual(choice_from_number("1", SAMPLE_OPTIONS), "Alpha")
        self.assertEqual(choice_from_number("3", SAMPLE_OPTIONS), "Gamma")


if __name__ == "__main__":
    unittest.main()
