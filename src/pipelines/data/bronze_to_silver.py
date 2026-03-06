"""Bronze to Silver Pipeline.

Cleans raw basketball game data: parse dates, extract home/away and opponent,
convert win/loss to binary, drop unnecessary columns, validate integrity.
"""

import pandas as pd

from constants.columns import (
    GAME_DATE,
    GAME_ID,
    IS_HOME,
    KEEP_COLUMNS,
    MATCHUP,
    OPPONENT_ABBREVIATION,
    TEAM_ABBREVIATION,
    TEAM_ID,
    WIN,
    WL,
)
from constants.nba import (
    DATE_FORMAT,
    GAME_LOGS_FILENAME,
    GAMES_FILENAME,
    HOME_GAME_MARKER,
    MATCHUP_OPPONENT_PATTERN,
    WIN_LETTER,
)
from constants.paths import BRONZE_DIR, SILVER_DIR
from src.utils.logger import logger


def parse_matchup(matchup: pd.Series) -> pd.DataFrame:
    """Extract home/away indicator and opponent from MATCHUP string.

    Args:
        matchup: Series of matchup strings (e.g. "LAL vs. GSW", "LAL @ GSW").

    Returns:
        DataFrame with IS_HOME (bool) and OPPONENT_ABBREVIATION columns.
    """
    is_home = matchup.str.contains(HOME_GAME_MARKER, regex=False)
    opponent = matchup.str.extract(MATCHUP_OPPONENT_PATTERN, expand=False)
    return pd.DataFrame({IS_HOME: is_home, OPPONENT_ABBREVIATION: opponent})


def clean_game_logs(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw game logs from bronze layer.

    Args:
        df: Raw game log DataFrame from NBA API.

    Returns:
        Cleaned DataFrame with standardized columns.
    """
    logger.info(f"Raw data shape: {df.shape}")

    # Parse game date
    df[GAME_DATE] = pd.to_datetime(df[GAME_DATE], format=DATE_FORMAT)

    # Extract home/away and opponent from matchup
    matchup_info = parse_matchup(df[MATCHUP])
    df[IS_HOME] = matchup_info[IS_HOME]
    df[OPPONENT_ABBREVIATION] = matchup_info[OPPONENT_ABBREVIATION]

    # Convert WL to binary
    df[WIN] = (df[WL] == WIN_LETTER).astype(int)

    # Keep only relevant columns
    df = df[KEEP_COLUMNS].copy()

    # Validate no duplicate team-game pairs
    dupes = df.duplicated(subset=[TEAM_ID, GAME_ID])
    if dupes.any():
        n_dupes = dupes.sum()
        logger.warning(f"Dropping {n_dupes} duplicate (TEAM_ID, GAME_ID) rows")
        df = df.drop_duplicates(subset=[TEAM_ID, GAME_ID])

    # Sort by date for consistent ordering
    df = df.sort_values([GAME_DATE, GAME_ID, TEAM_ABBREVIATION]).reset_index(drop=True)

    logger.info(f"Cleaned data shape: {df.shape}")
    return df


def bronze_to_silver():
    """Pipeline to transform raw basketball data to cleaned silver data."""
    input_path = BRONZE_DIR / GAME_LOGS_FILENAME
    logger.info(f"Reading game data from {input_path}")
    games = pd.read_parquet(input_path)

    logger.info("Cleaning game data")
    games = clean_game_logs(games)

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    output_path = SILVER_DIR / GAMES_FILENAME
    logger.info(f"Writing cleaned data to {output_path}")
    games.to_parquet(output_path, index=False)


if __name__ == "__main__":
    logger.info("Starting Bronze to Silver pipeline")
    bronze_to_silver()
    logger.info("Finished Bronze to Silver pipeline")
