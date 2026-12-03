"""Two OPTIONAL AI-assisted extra tools for NBA Strategy Lab, Lab 4.

AI assistance disclosure: The two extra tools and their shared data loader
were generated with ChatGPT assistance. The student must read, test,
understand, and adapt this code before using it in the project/demo.

These are the TWO AI-PERMITTED EXTRA TOOLS, not the two student-written
required data-processing tools. Do not count them toward that requirement.
"""

from nba_data import load_raw, normalize_games


# AI-assisted helper used only by the two AI-assisted extra tools below.
def _load_team_game_records():
    """Read the same historical NBA game and team CSVs as the Lab 3 dashboard."""
    games = load_raw("games.csv")
    teams = load_raw("teams.csv")
    return normalize_games(
        games.to_csv(index=False).encode("utf-8"),
        teams.to_csv(index=False).encode("utf-8"),
    )


# AI-assisted extra tool #1 — from the Dream Project Plan's Coaching Issues Detector.
def find_coaching_gaps(team_name: str, season: int) -> dict:
    """Identify an NBA team's largest below-league-average statistical gaps.

    Args:
        team_name: Full NBA team name, for example 'Boston Celtics'.
        season: Starting year of the NBA season, for example 2021 for 2021-22.
    """
    df = _load_team_game_records()
    season_games = df[df["season"] == season]
    if season_games.empty:
        return {"error": f"No historical games for season {season}."}

    options = season_games["team"].dropna().unique().tolist()
    match = next((name for name in options if name.casefold() == team_name.strip().casefold()), None)
    if match is None:
        return {"error": f"Team '{team_name}' not found for season {season}."}

    team_games = season_games[season_games["team"] == match]
    metrics = {
        "Points per game": "points", "Assists per game": "assists",
        "Rebounds per game": "rebounds", "Field goal percentage": "fg_pct",
        "Three-point percentage": "fg3_pct", "Free throw percentage": "ft_pct",
    }
    gaps = []
    for display, column in metrics.items():
        team_mean = team_games[column].mean()
        league_mean = season_games[column].mean()
        if team_mean != team_mean or league_mean != league_mean or league_mean == 0:
            continue
        gap_percent = (team_mean - league_mean) / abs(league_mean) * 100
        if gap_percent < 0:
            gaps.append({
                "metric": display, "team_average": round(float(team_mean), 2),
                "league_average": round(float(league_mean), 2),
                "gap_percent": round(float(gap_percent), 2),
            })
    gaps.sort(key=lambda item: item["gap_percent"])
    return {
        "team": match, "season": season, "games": len(team_games),
        "below_average_metrics": gaps[:3],
        "note": "Descriptive comparisons, not proof of causation or a prediction of wins.",
    }


# AI-assisted extra tool #2 — from the Dream Project Plan's Home vs Away feature.
def compare_home_away(team_name: str, season: int) -> dict:
    """Compare an NBA team's historical home and away results for a season.

    Args:
        team_name: Full NBA team name, for example 'Golden State Warriors'.
        season: Starting year of the NBA season, for example 2021 for 2021-22.
    """
    df = _load_team_game_records()
    season_games = df[df["season"] == season]
    options = season_games["team"].dropna().unique().tolist()
    match = next((name for name in options if name.casefold() == team_name.strip().casefold()), None)
    if match is None:
        return {"error": f"Team '{team_name}' not found for season {season}."}
    team_games = season_games[season_games["team"] == match]
    splits = {}
    for location in ["Home", "Away"]:
        subset = team_games[team_games["location"] == location]
        games = len(subset)
        wins = int(subset["win"].sum()) if games else 0
        splits[location.lower()] = {
            "games": games, "wins": wins, "losses": games - wins,
            "win_rate_percent": round(wins / games * 100, 1) if games else None,
            "points_per_game": round(float(subset["points"].mean()), 1) if games else None,
            "fg_pct": round(float(subset["fg_pct"].mean()), 1) if games else None,
        }
    return {
        "team": match, "season": season, "splits": splits,
        "note": "Historical records may include postseason games; location does not prove cause.",
    }
