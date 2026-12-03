"""NBA Strategy Lab: welcome and methodology."""
import streamlit as st

st.set_page_config(page_title="NBA Strategy Lab", layout="wide")

st.title("NBA Strategy Lab")
st.subheader("Find the patterns behind winning basketball")
st.markdown("**CS 1301 · Georgia Tech · Fall 2026**  ")
st.caption("Created by Shubhi Mittal (Computer Science) and Allison Runke (Industrial Engineering)")

st.write(
    "What separates a win from a loss? NBA Strategy Lab helps coaches, fans, and sports "
    "analysts explore game statistics, compare teams, and identify potential areas for improvement. "
    "Choose a season and team, then investigate the results using interactive charts."
)

left, right, third = st.columns(3)
with left:
    st.info("**1 · Winning Formula**\n\nCompare the box-score statistics of wins and losses.")
with right:
    st.info("**2 · Team & Season Trends**\n\nCompare two teams and follow performance over time.")
with third:
    st.info("**3 · Coaching Insights**\n\nExplore league benchmarks and home-court differences.")

st.header("Explore the app")

st.markdown(
    "- **NBA Data Dashboard** — five interactive analyses using real historical NBA game records.\n"
    "- **Courtside Chatbot** — discuss basketball strategy with a Gemini-powered assistant. "
    "This Lab 3 page explains concepts without dataset lookup tools.\n"
    "- **Courtside AI Analyst (Lab 4 Agent)** — analyze real historical NBA records "
    "using four Python tools, with AI answers, tool-call evidence, and visual comparisons."
)


st.header("About the data")
st.write(
    "Data: the public **hamzas/nba-games** dataset on Hugging Face. "
    "The dashboard reads `games.csv` and `teams.csv`; it uses historical game-level "
    "points, assists, rebounds, shooting percentages, dates, and results."
)
st.link_button("View dataset source", "https://huggingface.co/datasets/hamzas/nba-games")
st.caption(
    "These are descriptive comparisons, not proof of cause and effect. "
    "The dataset may not include the current NBA season."
)
