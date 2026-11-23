"""Shared NBA game data loading and descriptive statistics.

Source: https://huggingface.co/datasets/hamzas/nba-games
No LLMs are involved in statistical calculations.
"""
from io import BytesIO
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent / "data"
BASE = "https://huggingface.co/datasets/hamzas/nba-games/resolve/main"
REQUIRED_GAME_COLUMNS = {
    "GAME_DATE_EST", "SEASON", "HOME_TEAM_ID", "VISITOR_TEAM_ID", "PTS_home",
    "PTS_away", "AST_home", "AST_away", "REB_home", "REB_away",
    "FG_PCT_home", "FG_PCT_away", "FG3_PCT_home", "FG3_PCT_away",
    "FT_PCT_home", "FT_PCT_away", "HOME_TEAM_WINS",
}
REQUIRED_TEAM_COLUMNS = {"TEAM_ID", "CITY", "NICKNAME"}
METRICS = {
    "Points": "points", "Assists": "assists", "Rebounds": "rebounds",
    "Field goal %": "fg_pct", "Three-point %": "fg3_pct", "Free throw %": "ft_pct",
}
PERCENT_METRICS = {"fg_pct", "fg3_pct", "ft_pct"}


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_csv(filename):
    """Get a published CSV once, rather than making a request on every UI interaction."""
    response = requests.get(f"{BASE}/{filename}", timeout=18, headers={"User-Agent": "NBA-Strategy-Lab/1.0"})
    response.raise_for_status()
    return response.content


def load_raw(filename, uploaded=None):
    """Prefer uploaded data, then bundled files, then the public source."""
    if uploaded is not None:
        return pd.read_csv(uploaded)
    bundled = DATA_DIR / filename
    if bundled.is_file() and bundled.stat().st_size > 0:
        return pd.read_csv(bundled)
    return pd.read_csv(BytesIO(fetch_csv(filename)))


@st.cache_data(show_spinner=False)
def normalize_games(games_csv, teams_csv):
    """Convert each game into one home and one away team performance record."""
    games = pd.read_csv(BytesIO(games_csv))
    teams = pd.read_csv(BytesIO(teams_csv))
    missing_games = REQUIRED_GAME_COLUMNS.difference(games.columns)
    missing_teams = REQUIRED_TEAM_COLUMNS.difference(teams.columns)
    if missing_games or missing_teams:
        raise ValueError(f"Missing columns — games: {sorted(missing_games)}; teams: {sorted(missing_teams)}")
    teams = teams.copy()
    teams["TEAM_ID"] = pd.to_numeric(teams["TEAM_ID"], errors="coerce")
    teams["team_name"] = teams["CITY"].fillna("").str.strip() + " " + teams["NICKNAME"].fillna("").str.strip()
    name_map = teams.dropna(subset=["TEAM_ID"]).drop_duplicates("TEAM_ID").set_index("TEAM_ID")["team_name"].to_dict()
    games["game_date"] = pd.to_datetime(games["GAME_DATE_EST"], errors="coerce")
    games["season"] = pd.to_numeric(games["SEASON"], errors="coerce")
    games["home_win"] = pd.to_numeric(games["HOME_TEAM_WINS"], errors="coerce")

    side_records = []
    for side in ("home", "away"):
        home = side == "home"
        id_col = "HOME_TEAM_ID" if home else "VISITOR_TEAM_ID"
        points_col = "PTS_home" if home else "PTS_away"
        opponent_col = "PTS_away" if home else "PTS_home"
        part = pd.DataFrame({
            "game_id": games["GAME_ID"] if "GAME_ID" in games else games.index,
            "date": games["game_date"], "season": games["season"],
            "team_id": pd.to_numeric(games[id_col], errors="coerce"),
            "location": "Home" if home else "Away",
            "points": pd.to_numeric(games[points_col], errors="coerce"),
            "opponent_points": pd.to_numeric(games[opponent_col], errors="coerce"),
            "assists": pd.to_numeric(games[f"AST_{side}"], errors="coerce"),
            "rebounds": pd.to_numeric(games[f"REB_{side}"], errors="coerce"),
            "fg_pct": pd.to_numeric(games[f"FG_PCT_{side}"], errors="coerce") * 100,
            "fg3_pct": pd.to_numeric(games[f"FG3_PCT_{side}"], errors="coerce") * 100,
            "ft_pct": pd.to_numeric(games[f"FT_PCT_{side}"], errors="coerce") * 100,
            "win": games["home_win"] if home else 1 - games["home_win"],
        })
        side_records.append(part)
    records = pd.concat(side_records, ignore_index=True)
    records["team"] = records["team_id"].map(name_map)
    records["team"] = records["team"].fillna("Team " + records["team_id"].astype("Int64").astype(str))
    records = records.dropna(subset=["date", "season", "team_id", "win", "points"])
    records["season"] = records["season"].astype(int)
    records["win"] = records["win"].astype(int)
    return records.sort_values(["date", "game_id"]).reset_index(drop=True)


def format_metric(value, metric):
    if pd.isna(value):
        return "N/A"
    return f"{value:.1f}%" if metric in PERCENT_METRICS else f"{value:.1f}"


def season_label(season):
    return f"{season}–{str((season + 1) % 100).zfill(2)}"
