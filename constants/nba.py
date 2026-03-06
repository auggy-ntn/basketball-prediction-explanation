"""NBA domain constants used across the project.

This module centralizes magic strings and numbers related to NBA data
processing, basketball statistics formulas, and API interaction.
"""

# --- NBA API ---
TEAM_LEVEL_ABBREVIATION = "T"
API_REQUEST_TIMEOUT_SECONDS = 60

# --- Date parsing ---
DATE_FORMAT = "%Y-%m-%d"

# --- Matchup parsing ---
HOME_GAME_MARKER = "vs."
MATCHUP_OPPONENT_PATTERN = r"(?:vs\.|@)\s*(\w+)"

# --- Win/Loss encoding ---
WIN_LETTER = "W"

# --- Basketball statistics formula constants ---
# Weight of 3-point FGM in Effective Field Goal Percentage (EFG%)
EFG_THREE_POINT_WEIGHT = 0.5

# Dean Oliver's approximation for converting free throw attempts to possessions
FTA_POSSESSION_FACTOR = 0.44

# Ratings are computed per 100 possessions
POSSESSIONS_SCALING_FACTOR = 100

# --- Rest days ---
# Default rest days assumed for the first game of a season
DEFAULT_REST_DAYS = 7

# --- File names ---
GAME_LOGS_FILENAME = "game_logs.parquet"
GAMES_FILENAME = "games.parquet"
FEATURES_FILENAME = "features.parquet"

TRAIN_FILENAME = "train.parquet"
VAL_FILENAME = "val.parquet"
TEST_FILENAME = "test.parquet"
