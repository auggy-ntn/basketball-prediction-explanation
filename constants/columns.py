"""Column name constants used across the data pipeline.

This module centralizes all DataFrame column names to ensure consistency
and prevent typos. Column names are grouped by origin/purpose.
"""

# ── Raw columns from NBA API ────────────────────────────────────────────
SEASON = "SEASON"
TEAM_ID = "TEAM_ID"
TEAM_ABBREVIATION = "TEAM_ABBREVIATION"
TEAM_NAME = "TEAM_NAME"
GAME_ID = "GAME_ID"
GAME_DATE = "GAME_DATE"
MATCHUP = "MATCHUP"
WL = "WL"
MIN = "MIN"
FGM = "FGM"
FGA = "FGA"
FG_PCT = "FG_PCT"
FG3M = "FG3M"
FG3A = "FG3A"
FG3_PCT = "FG3_PCT"
FTM = "FTM"
FTA = "FTA"
FT_PCT = "FT_PCT"
OREB = "OREB"
DREB = "DREB"
REB = "REB"
AST = "AST"
STL = "STL"
BLK = "BLK"
TOV = "TOV"
PF = "PF"
PTS = "PTS"
PLUS_MINUS = "PLUS_MINUS"

# ── Derived columns (created by pipeline) ───────────────────────────────
IS_HOME = "IS_HOME"
OPPONENT_ABBREVIATION = "OPPONENT_ABBREVIATION"
WIN = "WIN"

# Four Factors & efficiency ratings
EFG_PCT = "EFG_PCT"
TOV_PCT = "TOV_PCT"
OREB_PCT = "OREB_PCT"
FT_RATE = "FT_RATE"
OFF_RATING = "OFF_RATING"
DEF_RATING = "DEF_RATING"
NET_RATING = "NET_RATING"
POINT_DIFF = "POINT_DIFF"
FG3_PCT_CLEAN = "FG3_PCT_CLEAN"

# Rest & matchup
REST_DAYS = "REST_DAYS"

# ── Opponent-prefixed columns ───────────────────────────────────────────
OPP_PREFIX = "OPP_"
OPP_TEAM_ID = "OPP_TEAM_ID"
OPP_TEAM_ID_JOIN = "OPP_TEAM_ID_JOIN"
OPP_DREB = "OPP_DREB"
OPP_PTS = "OPP_PTS"
OPP_REST_DAYS = "OPP_REST_DAYS"

# ── Column name prefixes for dynamic naming ─────────────────────────────
TEAM_PREFIX = "TEAM_"
DIFF_PREFIX = "DIFF_"

# ── Column groups ───────────────────────────────────────────────────────
# Columns to keep from raw game logs (bronze → silver)
KEEP_COLUMNS = [
    SEASON,
    TEAM_ID,
    TEAM_ABBREVIATION,
    TEAM_NAME,
    GAME_ID,
    GAME_DATE,
    IS_HOME,
    OPPONENT_ABBREVIATION,
    WIN,
    MIN,
    FGM,
    FGA,
    FG_PCT,
    FG3M,
    FG3A,
    FG3_PCT,
    FTM,
    FTA,
    FT_PCT,
    OREB,
    DREB,
    REB,
    AST,
    STL,
    BLK,
    TOV,
    PF,
    PTS,
    PLUS_MINUS,
]

# Box-score columns needed from the opponent's row
OPPONENT_BOX_COLS = [
    FGM,
    FGA,
    FG3M,
    FG3A,
    FTM,
    FTA,
    OREB,
    DREB,
    REB,
    AST,
    STL,
    BLK,
    TOV,
    PF,
    PTS,
]

# Derived stat columns computed by compute_derived_stats()
DERIVED_STAT_COLS = [
    EFG_PCT,
    TOV_PCT,
    OREB_PCT,
    FT_RATE,
    OFF_RATING,
    DEF_RATING,
    NET_RATING,
    POINT_DIFF,
    FG3_PCT_CLEAN,
]

# Columns to compute rolling averages for
ROLLING_MEAN_COLS = [
    EFG_PCT,
    TOV_PCT,
    OREB_PCT,
    FT_RATE,
    OFF_RATING,
    DEF_RATING,
    NET_RATING,
    POINT_DIFF,
    FG3_PCT_CLEAN,
    PTS,
    WIN,
]

# Columns to compute rolling std dev for (consistency metrics)
ROLLING_STD_COLS = [POINT_DIFF, PTS]

# Differential columns (team - opponent rolling stats)
DIFFERENTIAL_COLS = [EFG_PCT, OFF_RATING, NET_RATING, POINT_DIFF, WIN]

# Identity columns for the gold dataset
ID_COLS = [GAME_ID, GAME_DATE, SEASON, TEAM_ABBREVIATION, OPPONENT_ABBREVIATION]

# Context columns for the gold dataset
CONTEXT_COLS = [IS_HOME, REST_DAYS, OPP_REST_DAYS]
