"""Bronze to Silver Pipeline.

Cleans raw basketball game data: standardize team names, parse dates,
handle missing values, and normalize column formats.
"""

from constants.paths import SILVER_DIR
from src.utils.logger import logger

# Pipeline Steps
# Define your functions here and call them in the bronze_to_silver function.
# Examples:
#   - clean_game_logs(): standardize team abbreviations, parse game dates
#   - clean_team_stats(): normalize per-game statistics, handle missing records


def bronze_to_silver():
    """Pipeline to transform raw basketball data to cleaned silver data.

    This function uses the previously defined functions to read bronze data,
    process it, and write the silver data.

    To add a step to this pipeline, define the function above and call it here.
    """
    # The structure is always the same:

    # 1. Read data from bronze:
    # logger.info(f"Reading game data from {BRONZE_DIR / 'games.csv'}")
    # games = pd.read_csv(BRONZE_DIR / "games.csv")

    # 2. Process data (standardize team names, parse dates, drop bad rows)
    # logger.info("Cleaning game data")
    # games = clean_game_logs(games)

    # 3. Write data to silver
    # logger.info(f"Writing cleaned data to {SILVER_DIR / 'games.parquet'}")
    # games.to_parquet(SILVER_DIR / "games.parquet", index=False)

    # Ensure silver directory exists
    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    pass


if __name__ == "__main__":
    # Execute the pipeline --> Called using DVC
    logger.info("Starting Bronze to Silver pipeline")
    bronze_to_silver()
    logger.info("Finished Bronze to Silver pipeline")
