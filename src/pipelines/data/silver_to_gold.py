"""Silver to Gold Pipeline.

Engineers features for basketball game prediction: compute team ratings,
rolling win/loss averages, opponent strength metrics, and home/away splits.
"""

from constants.paths import (
    GOLD_DIR,
)
from src.utils.logger import logger

# Pipeline Steps
# Define your functions here and call them in the silver_to_gold function.
# Examples:
#   - compute_team_ratings(): Elo or similar rating per team over time
#   - compute_rolling_averages(): rolling win%, points scored/allowed
#   - build_matchup_features(): combine team + opponent features per game


def silver_to_gold():
    """Pipeline to transform cleaned game data to model-ready features.

    This function uses the previously defined functions to read silver data,
    engineer features, and write the gold dataset.

    To add a step to this pipeline, define the function above and call it here.
    """
    # The structure is always the same:

    # 1. Read data from silver:
    # logger.info(f"Reading cleaned games from {SILVER_DIR / 'games.parquet'}")
    # games = pd.read_parquet(SILVER_DIR / "games.parquet")

    # 2. Engineer features (team ratings, rolling stats, opponent features)
    # logger.info("Computing team ratings and rolling averages")
    # features = build_matchup_features(games)

    # 3. Write data to gold
    # logger.info(f"Writing features to {GOLD_DIR / 'features.parquet'}")
    # features.to_parquet(GOLD_DIR / "features.parquet", index=False)

    # Ensure gold directory exists
    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    pass


if __name__ == "__main__":
    # Execute the pipeline --> Called using DVC
    logger.info("Starting Silver to Gold pipeline")
    silver_to_gold()
    logger.info("Finished Silver to Gold pipeline")
