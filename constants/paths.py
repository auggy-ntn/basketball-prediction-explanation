"""Path configurations for the project.

This module centralizes all path definitions to ensure consistency across the project.
"""

from pathlib import Path

from constants.nba import (
    FEATURES_FILENAME,
    GAME_LOGS_FILENAME,
    GAMES_FILENAME,
    TEST_FILENAME,
    TRAIN_FILENAME,
    VAL_FILENAME,
)

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"

BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"

# Configuration directory
CONFIG_DIR = PROJECT_ROOT / "config"

# Model artifacts
MODELS_DIR = PROJECT_ROOT / "models"

# Predictions
PREDICTIONS_DIR = DATA_DIR / "predictions"

# DVC params file
PARAMS_FILE = PROJECT_ROOT / "params.yaml"


# --- File paths (imported from constants.nba) ---

# Bronze data file paths
GAME_LOGS_FILE_PATH = BRONZE_DIR / GAME_LOGS_FILENAME

# Silver data file paths
GAMES_FILE_PATH = SILVER_DIR / GAMES_FILENAME

# Gold data file paths
FEATURES_FILE_PATH = GOLD_DIR / FEATURES_FILENAME
TRAIN_FILE_PATH = GOLD_DIR / TRAIN_FILENAME
VAL_FILE_PATH = GOLD_DIR / VAL_FILENAME
TEST_FILE_PATH = GOLD_DIR / TEST_FILENAME
