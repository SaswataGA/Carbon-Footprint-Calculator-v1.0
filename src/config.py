"""
config.py
---------
Loads application settings and emission factors from the config folder.
"""

import json
import os
import logging

logger = logging.getLogger("carbon_calculator.config")

DEFAULT_CONFIG = {
    "database_path": "data/carbon.db",
    "log_file": "logs/app.log",
}

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
SETTINGS_PATH = os.path.join(CONFIG_DIR, "settings.json")
FACTORS_PATH = os.path.join(CONFIG_DIR, "emission_factors.json")


def load_config(path: str = SETTINGS_PATH) -> dict:
    if not os.path.exists(path):
        logger.warning("Settings file not found at %s. Using defaults.", path)
        return DEFAULT_CONFIG.copy()
    try:
        with open(path, "r", encoding="utf-8") as f:
            user_config = json.load(f)
        merged = DEFAULT_CONFIG.copy()
        merged.update(user_config)
        return merged
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Failed to load settings (%s). Using defaults.", e)
        return DEFAULT_CONFIG.copy()


def _strip_comments(value):
    """
    Recursively remove documentation-only "_comment" keys from a dict,
    at every nesting level - not just the top level. The emission
    factors JSON has "_comment" keys both at the top level and inside
    nested category dicts (transport_kg_per_km, etc.), and both need
    stripping or a "_comment" string would leak into the CLI as if it
    were a real selectable option.
    """
    if isinstance(value, dict):
        return {k: _strip_comments(v) for k, v in value.items() if not k.startswith("_comment")}
    return value


def load_emission_factors(path: str = FACTORS_PATH) -> dict:
    """
    Load the emission factors reference data. Unlike settings, there is
    no sensible hard-coded fallback here - if this file is missing or
    corrupted, the app cannot calculate anything meaningful, so this
    raises rather than silently using made-up numbers.
    """
    with open(path, "r", encoding="utf-8") as f:
        factors = json.load(f)
    return _strip_comments(factors)
