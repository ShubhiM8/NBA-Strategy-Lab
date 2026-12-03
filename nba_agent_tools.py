"""Historical NBA data-processing tools for the Courtside AI Agent.

AI-assisted code disclosure: ChatGPT assisted with this module, including
its function definitions and logic. Review it against your course rules
and be prepared to explain each calculation at the demonstration.
"""
from nba_extra_tools import _load_team_game_records


def get_team_season_stats(team_name: str, season: int) -> dict:
    """Return team season record and box-score averages from historical games.

    Args:
        team_name: Full NBA team name, such as 'Boston Celtics'.
        season: Season starting year, e.g. 2021 for the 2021-22 season.
    """
    games = _load_team_game_records()
    season_games = games[games["season"] == season]
    if season_games.empty:
        return {"error": f"No game records available for season {season}."}
    candidates = sorted(season_games["team"].dropna().unique().tolist())
    team = next((n for n in candidates if n.casefold() == team_name.strip().casefold()), None)
    if team is None:
        return {"error": f"No team named '{team_name}' in season {season}. Use a full team name like 'Boston Celtics'."}
    rows = season_games[season_games["team"] == team]
    wins = int(rows["win"].sum())
    size = len(rows)
    averages = {}
    for label, column in {
        "points_per_game": "points", "assists_per_game": "assists",
        "rebounds_per_game": "rebounds", "field_goal_pct": "fg_pct",
        "three_point_pct": "fg3_pct", "free_throw_pct": "ft_pct",
    }.items():
        number = rows[column].mean()
        averages[label] = round(float(number), 2) if number == number else None
    return {
        "team": team, "season": season, "games": size,
        "wins": wins, "losses": size - wins,
        "win_rate_pct": round(wins / size * 100, 1),
        "averages": averages,
        "note": "Game means from the bundled historical data; postseason games may be included.",
    }


def compare_win_loss_stats(team_name: str, season: int) -> dict:
    """Compare an NBA team's average box-score statistics in wins versus losses.

    Args:
        team_name: Full NBA team name, for example 'Los Angeles Lakers'.
        season: Season starting year, for example 2021 for 2021-22.
    """
    games = _load_team_game_records()
    season_games = games[games["season"] == season]
    if season_games.empty:
        return {"error": f"No game records available for season {season}."}
    teams = season_games["team"].dropna().unique().tolist()
    team = next((n for n in teams if n.casefold() == team_name.strip().casefold()), None)
    if team is None:
        return {"error": f"No team named '{team_name}' in season {season}."}
    subset = season_games[season_games["team"] == team]
    groups = {}
    for label, outcome in [("wins", 1), ("losses", 0)]:
        group = subset[subset["win"] == outcome]
        summary = {"games": len(group)}
        for metric, column in {
            "points_per_game": "points", "assists_per_game": "assists",
            "rebounds_per_game": "rebounds", "field_goal_pct": "fg_pct",
            "three_point_pct": "fg3_pct",
        }.items():
            value = group[column].mean()
            summary[metric] = round(float(value), 2) if value == value else None
        groups[label] = summary
    return {
        "team": team, "season": season, "groups": groups,
        "note": "These are differences associated with game outcomes, not causes of winning.",
    }
