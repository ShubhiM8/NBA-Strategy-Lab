"""Five NBA analyses based on actual external CSV game records."""
from io import BytesIO
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nba_data import (METRICS, PERCENT_METRICS, format_metric, load_raw,
                      normalize_games, season_label)

st.set_page_config(page_title="NBA Data Dashboard", layout="wide")
st.title("NBA Data Dashboard")
st.caption("Historical NBA statistics · Interactive coaching analysis · All calculations performed in Python")

with st.sidebar:
    st.header("Data source")
    st.caption("The app downloads public CSV files on first use. If access is blocked, upload the two files below.")
    uploaded_games = st.file_uploader("games.csv (optional)", type="csv", key="games_upload")
    uploaded_teams = st.file_uploader("teams.csv (optional)", type="csv", key="teams_upload")
    st.link_button("Download games.csv", "https://huggingface.co/datasets/hamzas/nba-games/resolve/main/games.csv")
    st.link_button("Download teams.csv", "https://huggingface.co/datasets/hamzas/nba-games/resolve/main/teams.csv")

try:
    with st.spinner("Loading real NBA data…"):
        games_raw = load_raw("games.csv", uploaded_games)
        teams_raw = load_raw("teams.csv", uploaded_teams)
        records = normalize_games(games_raw.to_csv(index=False).encode(), teams_raw.to_csv(index=False).encode())
except Exception as exc:
    st.error("NBA CSV files could not be loaded. Upload games.csv and teams.csv in the sidebar to continue.")
    st.caption(f"Diagnostic: {type(exc).__name__}: {exc}")
    st.stop()

if records.empty:
    st.warning("No valid games found in the selected data files.")
    st.stop()

seasons = sorted(records["season"].unique().tolist(), reverse=True)
valid_seasons = [year for year in seasons if len(records[records["season"] == year]) >= 40]
if valid_seasons:
    seasons = valid_seasons
suggested_season = 2021 if 2021 in seasons else seasons[0]
with st.container(border=True):
    c1, c2, c3 = st.columns([1, 1.4, 1.4])
    with c1:
        season = st.selectbox("NBA season", seasons, index=seasons.index(suggested_season), format_func=season_label)
    season_df = records[records["season"] == season].copy()
    teams = sorted(season_df["team"].dropna().unique().tolist())
    with c2:
        primary = st.selectbox("Team to analyze", teams, index=teams.index("Boston Celtics") if "Boston Celtics" in teams else 0)
    with c3:
        alternatives = [t for t in teams if t != primary]
        comparison = st.selectbox("Team to compare", alternatives, index=alternatives.index("Golden State Warriors") if "Golden State Warriors" in alternatives else 0)

selected = season_df[season_df["team"] == primary].sort_values("date").copy()
other = season_df[season_df["team"] == comparison].sort_values("date").copy()
if selected.empty:
    st.warning("No games found for that selection.")
    st.stop()

wins = int(selected["win"].sum())
losses = len(selected) - wins
m1, m2, m3, m4 = st.columns(4)
m1.metric("Games in dataset", len(selected))
m2.metric("Wins", wins)
m3.metric("Losses", losses)
m4.metric("Win rate", f"{wins / len(selected):.1%}")
st.caption(f"Showing {primary}, {season_label(season)} · This may include postseason games when present in the source.")

win_tab, versus_tab, weakness_tab, trend_tab, home_tab = st.tabs([
    "Winning Formula", "Team Comparison", "Coaching Issues",
    "Season Trends", "Home vs Away"
])

with win_tab:
    st.subheader("1. Winning Formula Analyzer")
    st.write("Do the team's box-score statistics look different when it wins?")
    metric_label = st.selectbox("Choose a statistic", list(METRICS), key="winning_metric")
    metric = METRICS[metric_label]
    summary = selected.groupby("win")[metric].mean().reindex([1, 0])
    chart_data = pd.DataFrame({"Outcome": ["Wins", "Losses"], "Average": summary.values})
    fig = px.bar(chart_data, x="Outcome", y="Average", color="Outcome", text_auto=".1f", color_discrete_map={"Wins": "#1b9e77", "Losses": "#d95f02"})
    fig.update_layout(showlegend=False, yaxis_title=f"Average {metric_label}")
    st.plotly_chart(fig, use_container_width=True)
    if summary.notna().all():
        diff = summary.loc[1] - summary.loc[0]
        direction = "higher" if diff > 0 else "lower" if diff < 0 else "equal"
        unit = "percentage points" if metric in PERCENT_METRICS else "per game"
        st.info(f"**Observation:** {primary} averaged {abs(diff):.1f} {unit} {direction} {metric_label.lower()} in wins than losses. This is an association, not proof of causation.")
    else:
        st.warning("Not enough wins and losses with available statistics for this comparison.")

with versus_tab:
    st.subheader("2. Team Strategy Comparison")
    team_metric = st.selectbox("Statistic to compare", list(METRICS), key="compare_metric")
    col = METRICS[team_metric]
    pair = pd.DataFrame({"Team": [primary, comparison], "Average": [selected[col].mean(), other[col].mean()]})
    fig2 = px.bar(pair, x="Team", y="Average", color="Team", text_auto=".1f")
    fig2.update_layout(showlegend=False, yaxis_title=f"Average {team_metric}")
    st.plotly_chart(fig2, use_container_width=True)
    table = pd.DataFrame({
        "Metric": list(METRICS),
        primary: [format_metric(selected[c].mean(), c) for c in METRICS.values()],
        comparison: [format_metric(other[c].mean(), c) for c in METRICS.values()],
    })
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.caption("Per-game means across all available games; percentage values are averaged per game.")

with weakness_tab:
    st.subheader("3. Coaching Issues Detector")
    st.write("Find team metrics below the league's game-level average. A gap is a starting point for investigation, not automatically a coaching problem.")
    gap_rows = []
    for display, col in METRICS.items():
        t = selected[col].mean()
        league = season_df[col].mean()
        if pd.notna(t) and pd.notna(league) and league != 0:
            gap_rows.append({"Metric": display, "Team": t, "League": league, "Gap %": 100 * (t - league) / abs(league)})
    gaps = pd.DataFrame(gap_rows)
    if gaps.empty:
        st.warning("No comparable statistics in this season.")
    else:
        gaps = gaps.sort_values("Gap %")
        fig3 = px.bar(gaps, x="Gap %", y="Metric", orientation="h", color="Gap %", color_continuous_scale="RdYlGn")
        fig3.add_vline(x=0, line_color="gray")
        fig3.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)
        lower = gaps[gaps["Gap %"] < 0].head(3)
        if len(lower):
            st.info("**Potential areas to investigate:** " + ", ".join(lower["Metric"].tolist()) + ". The ranking is a simple relative gap, not a model of which improvement would produce more wins.")
        else:
            st.success("The team is at or above the league average in all displayed categories.")
        st.caption("Higher is better for the six available metrics; turnover statistics are not included in these files. League means use available team-game records.")

with trend_tab:
    st.subheader("4. Performance Pattern Tracker")
    trend_metric = st.selectbox("Statistic across the season", list(METRICS), key="trend_metric")
    rolling = st.slider("Games in moving average", min_value=2, max_value=15, value=5)
    col = METRICS[trend_metric]
    timeline = selected[["date", col]].dropna().reset_index(drop=True)
    timeline["Game number"] = range(1, len(timeline) + 1)
    timeline["Moving average"] = timeline[col].rolling(rolling, min_periods=1).mean()
    fig4 = px.line(timeline, x="Game number", y=[col, "Moving average"], labels={"value": trend_metric, "variable": "Series"})
    fig4.update_traces(line_width=3, selector={"name": "Moving average"})
    st.plotly_chart(fig4, use_container_width=True)
    st.caption("The moving average smooths recent results. Game order is chronological, including available postseason games.")

with home_tab:
    st.subheader("5. Home vs Away Analyzer")
    home_stat = st.selectbox("Home-away comparison", ["Win rate"] + list(METRICS), key="location_metric")
    if home_stat == "Win rate":
        group = selected.groupby("location")["win"].mean().mul(100).reset_index(name="Average")
        axis = "Win rate (%)"
    else:
        group = selected.groupby("location")[METRICS[home_stat]].mean().reset_index(name="Average")
        axis = f"Average {home_stat}"
    fig5 = px.bar(group, x="location", y="Average", color="location", text_auto=".1f", category_orders={"location": ["Home", "Away"]})
    fig5.update_layout(showlegend=False, xaxis_title="Game location", yaxis_title=axis)
    st.plotly_chart(fig5, use_container_width=True)
    home_games = selected[selected["location"] == "Home"]
    away_games = selected[selected["location"] == "Away"]
    a, b = st.columns(2)
    with a:
        st.metric("Home record", f"{int(home_games['win'].sum())}–{len(home_games) - int(home_games['win'].sum())}")
    with b:
        st.metric("Away record", f"{int(away_games['win'].sum())}–{len(away_games) - int(away_games['win'].sum())}")
    st.caption("Home/away splits show historical differences; they do not establish that location caused the results.")

with st.expander("Data coverage & methods"):
    st.write(f"**Source:** hamzas/nba-games on Hugging Face. **Selected season:** {season_label(season)}. **Season game records:** {len(season_df):,} (one per team per game).")
    st.write(f"**Dates available:** {season_df['date'].min().date()} through {season_df['date'].max().date()}.")
    st.write("We convert each game into a home-team row and an away-team row. All averages, comparisons, and trend calculations are performed locally in Python without AI.")
    st.link_button("Source & documentation", "https://huggingface.co/datasets/hamzas/nba-games")
