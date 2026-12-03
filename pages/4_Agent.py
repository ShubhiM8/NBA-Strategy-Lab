"""Lab 4: data-grounded NBA agent with tool transparency and layouts.

AI assistance disclosure: ChatGPT helped write this agent page, agent
configuration, tool-display UI, error handling, and layout. This should be
reviewed in light of the instructor's authorization and explained at demo.
The tool-call parsing loop is adapted from the professor's provided lesson.
"""
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from pydantic_ai import Agent

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nba_agent_tools import get_team_season_stats, compare_win_loss_stats
from nba_extra_tools import find_coaching_gaps, compare_home_away

st.set_page_config(page_title="Courtside AI Analyst | NBA Strategy Lab", layout="wide")

st.title("Courtside AI Analyst")
st.caption("Ask a question. The agent looks up historical NBA records, then shows its evidence.")

with st.container(border=True):
    a, b, c = st.columns(3)
    with a:
        st.metric("Data source", "NBA games")
    with b:
        st.metric("Available tools", "4")
    with c:
        st.metric("Evidence", "Visible")
    st.caption("Historical team game summaries (not live scores). Results may include playoffs; statistical differences do not establish causation.")

with st.sidebar:
    st.header("Courtside AI")
    st.markdown("**Try a question:**")
    st.markdown("• How did the Boston Celtics perform in 2021?\n\n• Compare Boston's assists in wins vs losses in 2021.\n\n• What were the Lakers' weaknesses in 2021?\n\n• How did the Warriors perform at home vs away in 2021?")
    st.info("Use the season's starting year: 2021 means 2021–22. Spell out team names.")
    st.warning("Your question is sent to Google Gemini. Do not enter personal information or API keys.")
    if st.button("Clear agent conversation", use_container_width=True):
        st.session_state.agent_chat = []
        st.session_state.agent_messages = []
        st.rerun()

key = ""
try:
    key = st.secrets.get("GOOGLE_API_KEY", "")
except Exception:
    pass
key = key or os.environ.get("GOOGLE_API_KEY", "")

if not key:
    st.error("Gemini API key not configured. Add GOOGLE_API_KEY to Streamlit Cloud Secrets or your local .streamlit/secrets.toml (never commit a real key to GitHub).")
    st.code('GOOGLE_API_KEY = "your-own-gemini-key"', language="toml")
    st.stop()

os.environ["GOOGLE_API_KEY"] = key

INSTRUCTIONS = (
    "You are Courtside AI Analyst, a concise and friendly NBA historical statistics assistant. "
    "For factual questions about team seasons, box-score statistics, wins, losses, "
    "home-vs-away games, and coaching gaps, YOU MUST call at least one relevant tool "
    "instead of relying on memory. For comparisons, call the needed tools for both teams. "
    "The available dataset contains historical team-game box scores, not current live stats, "
    "player stats, turnovers, or shot charts. Do not invent unsupported facts. "
    "Interpret 2021-22 as the season starting 2021; if no season is specified, ask the user "
    "to specify one before looking up data. Use exact full NBA team names as arguments. "
    "Treat tool error responses as missing data and explain clearly. Never claim "
    "correlation proves causation. Clarify that postseason games may be included. "
    "Summarize the key numbers and explain what they mean in plain English. "
    "Use prior conversation context for follow-up questions."
)

try:
    agent = Agent(
        "google:gemini-3.5-flash-lite",
        instructions=INSTRUCTIONS,
        tools=[get_team_season_stats, compare_win_loss_stats,
               find_coaching_gaps, compare_home_away],
    )
except Exception:
    st.error("Could not start the Gemini agent. Check the installed Pydantic AI version and model configuration.")
    st.stop()

if "agent_chat" not in st.session_state:
    st.session_state.agent_chat = []
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []


def show_evidence(calls, results):
    """Render logged tool steps and the returned numerical evidence.

    AI assistance disclosure: This display helper was written with ChatGPT.
    """
    with st.expander(f"How the agent answered · {len(calls)} tool call(s)", expanded=True):
        if not calls:
            st.warning("No tools called. Treat any factual statistical claims as unverified.")
        for idx, call in enumerate(calls, start=1):
            st.markdown(f"**Step {idx}: `{call['tool']}`**")
            st.json(call["args"])
        if results:
            st.markdown("**Raw tool results**")
            for idx, item in enumerate(results, start=1):
                with st.container(border=True):
                    st.caption(f"Result {idx} · {item['tool']}")
                    st.json(item["result"])

    if not results:
        return
    st.markdown("#### Statistical evidence")
    for item in results:
        tool = item["tool"]
        data = item["result"]
        if not isinstance(data, dict) or "error" in data:
            if isinstance(data, dict) and "error" in data:
                st.warning(data["error"])
            continue
        if tool == "get_team_season_stats":
            with st.container(border=True):
                st.markdown(f"**{data['team']} — {data['season']}–{str((data['season']+1)%100).zfill(2)}**")
                m1, m2, m3 = st.columns(3)
                m1.metric("Wins", data["wins"])
                m2.metric("Losses", data["losses"])
                m3.metric("Win rate", f"{data['win_rate_pct']}%")
                values = {k.replace("_", " ").title(): v for k, v in data["averages"].items() if v is not None}
                st.dataframe(pd.DataFrame([{"Metric": k, "Average": v} for k, v in values.items()]), hide_index=True, use_container_width=True)
        elif tool == "compare_win_loss_stats":
            with st.container(border=True):
                st.markdown(f"**{data['team']}: Wins vs. losses**")
                groups = data["groups"]
                rows = []
                for outcome, stats in groups.items():
                    rows.append({"Outcome": outcome.title(), **stats})
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
                chart = pd.DataFrame({"Outcome": ["Wins", "Losses"], "Points per game": [groups["wins"]["points_per_game"], groups["losses"]["points_per_game"]]}).set_index("Outcome")
                if chart["Points per game"].notna().all():
                    st.bar_chart(chart)
        elif tool == "find_coaching_gaps":
            with st.container(border=True):
                st.markdown(f"**{data['team']}: Below-league statistical gaps**")
                gaps = data["below_average_metrics"]
                if gaps:
                    st.dataframe(pd.DataFrame(gaps), hide_index=True, use_container_width=True)
                    st.bar_chart(pd.DataFrame(gaps).set_index("metric")[["gap_percent"]])
                else:
                    st.success("No below-average metrics identified among the selected box-score categories.")
        elif tool == "compare_home_away":
            with st.container(border=True):
                st.markdown(f"**{data['team']}: Home vs. away**")
                splits = data["splits"]
                rows = [{"Location": key.title(), **values} for key, values in splits.items()]
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
                st.bar_chart(pd.DataFrame(rows).set_index("Location")[["win_rate_percent"]])


main, guide = st.columns([2.4, 1], gap="large")
with guide:
    with st.container(border=True):
        st.subheader("Tools")
        st.markdown("**Team season stats** — wins, losses, shooting, assists")
        st.markdown("**Win/loss analyzer** — differences by outcome")
        st.markdown("**Coaching gaps** — below-league metrics")
        st.markdown("**Home vs away** — location comparison")
    with st.container(border=True):
        st.subheader("Tips")
        st.write("Use historical seasons in the available dataset. Ask a follow-up like ‘What about at home?’")

with main:
    answer_tab, help_tab = st.tabs(["Agent conversation", "Methodology"])
    with help_tab:
        st.write("Results are computed in Python from the same games.csv and teams.csv used by the NBA Data Dashboard. Gemini chooses tools, but the calculations come from the CSV files.")
        st.write("The data records final scores and box-score aggregates, not live results. Associations with winning are descriptive, not causal.")
    with answer_tab:
        for msg in st.session_state.agent_chat:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["role"] == "assistant" and "calls" in msg:
                    show_evidence(msg["calls"], msg["results"])

        prompt = st.chat_input("Ask about a team and season (e.g., Celtics in 2021)...")
        if prompt:
            st.session_state.agent_chat.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                with st.spinner("Consulting historical NBA data..."):
                    try:
                        result = agent.run_sync(prompt, message_history=st.session_state.agent_messages)
                        answer = str(result.output)
                        calls, results = [], []
                        # Tool-call parsing pattern supplied by professor's lab lesson.
                        for message in result.new_messages():
                            for part in message.parts:
                                if part.part_kind == "tool-call":
                                    calls.append({"tool": part.tool_name, "args": part.args_as_dict()})
                                elif part.part_kind == "tool-return":
                                    results.append({"tool": part.tool_name, "result": part.content})
                        st.session_state.agent_messages.extend(result.new_messages())
                        st.markdown(answer)
                        show_evidence(calls, results)
                        st.session_state.agent_chat.append({"role": "assistant", "content": answer, "calls": calls, "results": results})
                    except Exception as exc:
                        # Tell users what failed without leaking API credentials or private details.
                        message = "Sorry, I couldn't complete that question. Please try again or check the Gemini API connection."
                        if "RateLimit" in type(exc).__name__ or "429" in str(exc):
                            message = "Gemini is rate-limited right now. Please try again later."
                        elif "Timeout" in type(exc).__name__:
                            message = "The request timed out. Please retry."
                        st.error(message)
                        st.session_state.agent_chat.append({"role": "assistant", "content": message, "calls": [], "results": []})
