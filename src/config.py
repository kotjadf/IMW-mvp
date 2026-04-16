"""
Configuration module for IWM Goal Assistant MVP.

Handles environment settings, database paths, and application constants.
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

# Database configuration
DATABASE_URL = f"sqlite:///{DATA_DIR / 'iwm_dev.db'}"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)

# Application settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# Profile constants
PROFILE_DIMENSIONS = {
    "financial_readiness": ["Low", "Medium", "High"],
    "risk_appetite": ["Low", "Medium", "High"],
    "time_horizon": ["Short", "Medium", "Long"],
    "income_stability": ["Low", "Medium", "High"],
    "family_responsibility": ["None", "Partial", "High"],
    "entrepreneurial_spirit": ["Low", "Medium", "High"],
    "localization": ["Urban", "Mixed", "Rural"],
}

# Strategic constants for recommendation scoring
RECOMMENDATION_WEIGHTS = {
    "goal_fit": 0.30,
    "affordability_fit": 0.20,
    "risk_fit": 0.20,
    "horizon_fit": 0.15,
    "liquidity_fit": 0.10,
    "user_experience_fit": 0.05,
}

# Default contribution cluster distributions
CONTRIBUTION_CLUSTERS = {
    "low": {"min": 0.02, "max": 0.05, "label": "2-5%", "audience_share": 0.35},
    "medium": {"min": 0.08, "max": 0.12, "label": "around 10%", "audience_share": 0.40},
    "high": {"min": 0.10, "max": 1.0, "label": "more than 10%", "audience_share": 0.25},
}
