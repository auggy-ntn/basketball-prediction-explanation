"""Data Ingestion Pipeline.

Fetches team-level game logs from the NBA API for multiple seasons
and saves the raw data to the bronze layer as parquet.
"""

import time

from nba_api.stats.endpoints import LeagueGameLog
import pandas as pd
import yaml

from constants.columns import SEASON
from constants.nba import (
    API_REQUEST_TIMEOUT_SECONDS,
    GAME_LOGS_FILENAME,
    TEAM_LEVEL_ABBREVIATION,
)
from constants.paths import BRONZE_DIR, PARAMS_FILE
from src.utils.logger import logger


def load_params() -> dict:
    """Load data ingestion parameters from params.yaml."""
    with open(PARAMS_FILE) as f:
        params = yaml.safe_load(f)
    return params["data_ingestion"]


def fetch_season_game_logs(season: str, season_type: str) -> pd.DataFrame:
    """Fetch all team-level game logs for a single season.

    Args:
        season: NBA season string (e.g. "2023-24").
        season_type: Type of season (e.g. "Regular Season").

    Returns:
        DataFrame with all team game logs for the season.
    """
    logger.info(f"Fetching game logs for {season} ({season_type})")
    game_log = LeagueGameLog(
        player_or_team_abbreviation=TEAM_LEVEL_ABBREVIATION,
        season=season,
        season_type_all_star=season_type,
        timeout=API_REQUEST_TIMEOUT_SECONDS,
    )
    df = game_log.get_data_frames()[0]
    df[SEASON] = season
    logger.info(f"  Retrieved {len(df)} rows for {season}")
    return df


def ingest():
    """Fetch NBA game logs for all configured seasons and save to bronze."""
    params = load_params()
    seasons = params["seasons"]
    season_type = params["season_type"]
    delay = params["request_delay_seconds"]

    all_games = []
    for i, season in enumerate(seasons):
        df = fetch_season_game_logs(season, season_type)
        all_games.append(df)
        if i < len(seasons) - 1:
            logger.info(f"  Waiting {delay}s before next request...")
            time.sleep(delay)

    combined = pd.concat(all_games, ignore_index=True)
    logger.info(f"Total rows fetched: {len(combined)}")

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    output_path = BRONZE_DIR / GAME_LOGS_FILENAME
    combined.to_parquet(output_path, index=False)
    logger.info(f"Saved bronze data to {output_path}")


if __name__ == "__main__":
    logger.info("Starting data ingestion pipeline")
    ingest()
    logger.info("Finished data ingestion pipeline")
