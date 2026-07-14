"""
validators.py
-------------
Reusable input-validation helpers for the CLI layer.
"""

from datetime import datetime


def is_valid_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def is_positive_number(value: str) -> bool:
    try:
        return float(value) > 0
    except (ValueError, TypeError):
        return False


def is_valid_choice_number(value: str, options: list) -> bool:
    if not value.isdigit():
        return False
    n = int(value)
    return 1 <= n <= len(options)


def choice_from_number(value: str, options: list) -> str:
    return options[int(value) - 1]
