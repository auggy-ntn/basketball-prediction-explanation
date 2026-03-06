"""Silver to Gold Pipeline.

Engineers features for basketball game prediction: compute derived stats
(Four Factors, efficiency ratings), rolling averages, rest days, and
matchup differentials.
"""

import pandas as pd
import yaml

from constants.columns import (
    CONTEXT_COLS,
    DEF_RATING,
    DIFF_PREFIX,
    DIFFERENTIAL_COLS,
    EFG_PCT,
    FG3_PCT_CLEAN,
    FG3A,
    FG3M,
    FGA,
    FGM,
    FT_RATE,
    FTA,
    GAME_DATE,
    GAME_ID,
    ID_COLS,
    NET_RATING,
    OFF_RATING,
    OPP_DREB,
    OPP_PREFIX,
    OPP_PTS,
    OPP_REST_DAYS,
    OPP_TEAM_ID,
    OPP_TEAM_ID_JOIN,
    OPPONENT_BOX_COLS,
    OREB,
    OREB_PCT,
    POINT_DIFF,
    PTS,
    REST_DAYS,
    ROLLING_MEAN_COLS,
    ROLLING_STD_COLS,
    SEASON,
    TEAM_ID,
    TEAM_PREFIX,
    TOV,
    TOV_PCT,
    WIN,
)
from constants.nba import (
    DATE_FORMAT,
    DEFAULT_REST_DAYS,
    EFG_THREE_POINT_WEIGHT,
    FEATURES_FILENAME,
    FTA_POSSESSION_FACTOR,
    GAMES_FILENAME,
    POSSESSIONS_SCALING_FACTOR,
    TEST_FILENAME,
    TRAIN_FILENAME,
    VAL_FILENAME,
)
from constants.paths import GOLD_DIR, PARAMS_FILE, SILVER_DIR
from src.utils.logger import logger


def load_params() -> dict:
    """Load feature engineering parameters from params.yaml."""
    with open(PARAMS_FILE) as f:
        params = yaml.safe_load(f)
    return params


def join_opponent_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Self-join to get opponent box-score stats for each game row.

    Each game has two rows (one per team). We join on GAME_ID where
    TEAM_ID != opponent's TEAM_ID to get opponent stats.

    Args:
        df: Silver game data with one row per team per game.

    Returns:
        DataFrame with opponent box-score columns prefixed with OPP_.
    """
    # Create opponent view with renamed columns
    opp_cols = {TEAM_ID: OPP_TEAM_ID}
    for col in OPPONENT_BOX_COLS:
        opp_cols[col] = f"{OPP_PREFIX}{col}"

    opp = df[[GAME_ID, TEAM_ID] + OPPONENT_BOX_COLS].rename(columns=opp_cols)

    # Join: for each team's game row, get the other team's stats
    merged = df.merge(opp, on=GAME_ID, how="inner")
    # Keep only rows where opponent is the other team
    merged = merged[merged[TEAM_ID] != merged[OPP_TEAM_ID]].copy()
    merged = merged.drop(columns=[OPP_TEAM_ID])

    return merged


def compute_derived_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Four Factors and efficiency ratings from box-score stats.

    Args:
        df: DataFrame with team and opponent (OPP_) box-score columns.

    Returns:
        DataFrame with added derived stat columns (see DERIVED_STAT_COLS).
    """
    # Effective Field Goal Percentage
    df[EFG_PCT] = (df[FGM] + EFG_THREE_POINT_WEIGHT * df[FG3M]) / df[FGA]

    # Turnover Percentage
    df[TOV_PCT] = df[TOV] / (df[FGA] + FTA_POSSESSION_FACTOR * df[FTA] + df[TOV])

    # Offensive Rebound Percentage (team OREBs / available offensive rebounds)
    df[OREB_PCT] = df[OREB] / (df[OREB] + df[OPP_DREB])

    # Free Throw Rate
    df[FT_RATE] = df[FTA] / df[FGA]

    # Ratings per 100 possessions
    possessions = df[FGA] + FTA_POSSESSION_FACTOR * df[FTA] - df[OREB] + df[TOV]
    df[OFF_RATING] = (df[PTS] / possessions) * POSSESSIONS_SCALING_FACTOR
    df[DEF_RATING] = (df[OPP_PTS] / possessions) * POSSESSIONS_SCALING_FACTOR
    df[NET_RATING] = df[OFF_RATING] - df[DEF_RATING]

    # Point differential
    df[POINT_DIFF] = df[PTS] - df[OPP_PTS]

    # Clean 3-point percentage (handle zero attempts)
    df[FG3_PCT_CLEAN] = (df[FG3M] / df[FG3A].replace(0, float("nan"))).fillna(0)

    return df


def compute_rolling_features(
    df: pd.DataFrame, window: int, min_periods: int
) -> pd.DataFrame:
    """Compute shifted rolling averages and std devs per team.

    Uses shift(1) to ensure we only use stats from *prior* games,
    preventing data leakage.

    Args:
        df: DataFrame sorted by date with derived stats.
        window: Number of past games to average over.
        min_periods: Minimum games required for a valid rolling value.

    Returns:
        DataFrame with rolling feature columns added.
    """
    prefix = f"ROLL_{window}_"

    # Sort by team and date to ensure correct rolling order
    df = df.sort_values([TEAM_ID, GAME_DATE]).copy()

    grouped = df.groupby(TEAM_ID)

    # Rolling means with shift to prevent leakage
    for col in ROLLING_MEAN_COLS:
        rolled = grouped[col].transform(
            lambda x: x.shift(1).rolling(window=window, min_periods=min_periods).mean()
        )
        df[f"{TEAM_PREFIX}{prefix}{col}"] = rolled

    # Rolling std devs (consistency metrics)
    for col in ROLLING_STD_COLS:
        rolled = grouped[col].transform(
            lambda x: x.shift(1).rolling(window=window, min_periods=min_periods).std()
        )
        df[f"{TEAM_PREFIX}{prefix}{col}_STD"] = rolled

    return df


def compute_rest_days(df: pd.DataFrame) -> pd.DataFrame:
    """Compute days since previous game for each team.

    Defaults to 7 for the first game of each season.

    Args:
        df: DataFrame sorted by team and date.

    Returns:
        DataFrame with REST_DAYS column added.
    """
    df = df.sort_values([TEAM_ID, GAME_DATE]).copy()

    def _rest_days(group: pd.DataFrame) -> pd.Series:
        days = group[GAME_DATE].diff().dt.days
        return days.fillna(DEFAULT_REST_DAYS)

    df[REST_DAYS] = df.groupby(TEAM_ID, group_keys=False).apply(
        _rest_days, include_groups=False
    )
    return df


def build_matchup_features(df: pd.DataFrame, window: int) -> pd.DataFrame:
    """Join team rolling features with opponent rolling features and differentials.

    Args:
        df: DataFrame with team rolling features and rest days.
        window: Rolling window size (for column naming).

    Returns:
        DataFrame with opponent rolling features and differentials.
    """
    prefix = f"ROLL_{window}_"

    # Columns that are team rolling stats
    team_roll_cols = [c for c in df.columns if c.startswith(f"{TEAM_PREFIX}{prefix}")]

    # Create opponent rolling features by self-joining on GAME_ID
    opp_rename = {col: col.replace(TEAM_PREFIX, OPP_PREFIX) for col in team_roll_cols}
    opp_rename[TEAM_ID] = OPP_TEAM_ID_JOIN
    opp_rename[REST_DAYS] = OPP_REST_DAYS

    opp_features = df[[GAME_ID, TEAM_ID, REST_DAYS] + team_roll_cols].rename(
        columns=opp_rename
    )

    merged = df.merge(opp_features, on=GAME_ID, how="inner")
    merged = merged[merged[TEAM_ID] != merged[OPP_TEAM_ID_JOIN]].copy()
    merged = merged.drop(columns=[OPP_TEAM_ID_JOIN])

    # Compute differentials (team - opponent)
    for col in DIFFERENTIAL_COLS:
        team_col = f"{TEAM_PREFIX}{prefix}{col}"
        opp_col = f"{OPP_PREFIX}{prefix}{col}"
        merged[f"{DIFF_PREFIX}{prefix}{col}"] = merged[team_col] - merged[opp_col]

    return merged


def select_final_columns(df: pd.DataFrame, window: int) -> pd.DataFrame:
    """Select and order the final feature columns for the gold dataset.

    Args:
        df: Full DataFrame with all computed features.
        window: Rolling window size (for column naming).

    Returns:
        DataFrame with only the final feature columns.
    """
    prefix = f"ROLL_{window}_"

    team_roll = sorted(
        [c for c in df.columns if c.startswith(f"{TEAM_PREFIX}{prefix}")]
    )
    opp_roll = sorted([c for c in df.columns if c.startswith(f"{OPP_PREFIX}{prefix}")])
    diff_cols = sorted(
        [c for c in df.columns if c.startswith(f"{DIFF_PREFIX}{prefix}")]
    )
    target = [WIN]

    final_cols = ID_COLS + CONTEXT_COLS + team_roll + opp_roll + diff_cols + target
    return df[final_cols].copy()


def separate_splits(
    df: pd.DataFrame,
    train_start_date: pd.Timestamp | None = None,
    val_start_date: pd.Timestamp | None = None,
    test_start_date: pd.Timestamp | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Separate the gold dataset into train/val/test splits based on date.

    Args:
        df: Full gold DataFrame with features and target.
        train_start_date: Start date for training data (inclusive).
        val_start_date: Start date for validation data (inclusive).
        val_start_date: End date for validation data (inclusive).
        test_start_date: Start date for test data (inclusive).

    Returns:
        Tuple of (train_df, val_df, test_df) DataFrames.
    """
    df[GAME_DATE] = pd.to_datetime(df[GAME_DATE], format=DATE_FORMAT)

    # If any of the split boundaries are None, we set them to have
    # validation and test splits be shared on the last season
    last_season = df[SEASON].max()
    last_season_df = df[df[SEASON] == last_season]

    if train_start_date is None:
        train_start_date = df[GAME_DATE].min()
    if val_start_date is None:
        val_start_date = last_season_df[GAME_DATE].min()
    if test_start_date is None:
        test_start_date = last_season_df[GAME_DATE].median()

    # Ensure correct ordering of split boundaries
    if not (train_start_date < val_start_date < test_start_date):
        raise ValueError(
            "Invalid split dates: ensure train < val < test. "
            f"Got train_start_date={train_start_date}, "
            f"val_start_date={val_start_date}, "
            f"test_start_date={test_start_date}"
        )

    logger.info("Separating train/val/test splits with boundaries: ")
    logger.info(f"  train_start_date: {train_start_date}")
    logger.info(f"  val_start_date: {val_start_date}")
    logger.info(f"  test_start_date: {test_start_date}")
    logger.info(f"  Test end date (max in data): {df[GAME_DATE].max()}")

    train_df = df.loc[
        (df[GAME_DATE] >= train_start_date) & (df[GAME_DATE] < val_start_date)
    ].copy()

    val_df = df.loc[
        (df[GAME_DATE] >= val_start_date) & (df[GAME_DATE] < test_start_date)
    ].copy()

    test_df = df.loc[(df[GAME_DATE] >= test_start_date)].copy()

    return train_df, val_df, test_df


def silver_to_gold():
    """Pipeline to transform cleaned game data to model-ready features."""
    params = load_params()
    fe_params = params["feature_engineering"]
    split_params = params["splits"]
    window = fe_params["rolling_window"]
    min_periods = fe_params["min_games_required"]

    # Read silver data
    input_path = SILVER_DIR / GAMES_FILENAME
    logger.info(f"Reading cleaned games from {input_path}")
    df = pd.read_parquet(input_path)
    logger.info(f"Silver data shape: {df.shape}")

    # Join opponent box-score stats
    logger.info("Joining opponent stats")
    df = join_opponent_stats(df)
    logger.info(f"After opponent join: {df.shape}")

    # Compute derived stats (Four Factors, ratings)
    logger.info("Computing derived stats")
    df = compute_derived_stats(df)

    # Compute rest days
    logger.info("Computing rest days")
    df = compute_rest_days(df)

    # Compute rolling features per team
    logger.info(
        f"Computing rolling features (window={window}, min_periods={min_periods})"
    )
    df = compute_rolling_features(df, window=window, min_periods=min_periods)

    # Build matchup features (opponent rolling + differentials)
    logger.info("Building matchup features")
    df = build_matchup_features(df, window=window)

    # Select final columns
    df = select_final_columns(df, window=window)

    # Drop rows with NaN from rolling warm-up
    n_before = len(df)
    df = df.dropna().reset_index(drop=True)
    logger.info(f"Dropped {n_before - len(df)} warm-up rows, final shape: {df.shape}")

    # Separate train/val/test splits
    train_start_date = split_params.get("train_start_date")
    if train_start_date is not None:
        train_start_date = pd.Timestamp(train_start_date)
    val_start_date = split_params.get("val_start_date")
    if val_start_date is not None:
        val_start_date = pd.Timestamp(val_start_date)
    test_start_date = split_params.get("test_start_date")
    if test_start_date is not None:
        test_start_date = pd.Timestamp(test_start_date)

    train_df, val_df, test_df = separate_splits(
        df,
        train_start_date=train_start_date,
        val_start_date=val_start_date,
        test_start_date=test_start_date,
    )
    # Save
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    output_path = GOLD_DIR / FEATURES_FILENAME
    logger.info(f"Writing features to {output_path}")
    df.to_parquet(output_path, index=False)
    logger.info(f"Gold dataset: {df.shape[0]} rows, {df.shape[1]} columns")

    train_output_path = GOLD_DIR / TRAIN_FILENAME
    logger.info(
        f"Writing train split to {train_output_path} ({train_df.shape[0]} rows)"
    )
    train_df.to_parquet(train_output_path, index=False)

    val_output_path = GOLD_DIR / VAL_FILENAME
    logger.info(f"Writing val split to {val_output_path} ({val_df.shape[0]} rows)")
    val_df.to_parquet(val_output_path, index=False)

    test_output_path = GOLD_DIR / TEST_FILENAME
    logger.info(f"Writing test split to {test_output_path} ({test_df.shape[0]} rows)")
    test_df.to_parquet(test_output_path, index=False)


if __name__ == "__main__":
    logger.info("Starting Silver to Gold pipeline")
    silver_to_gold()
    logger.info("Finished Silver to Gold pipeline")
