# NBA Strategy Lab — CS 1301 Web Dev Labs 3 & 4

Developed by Shubhi Mittal & Allison Runke. Uses bundled historical NBA data from the [hamzas/nba-games dataset](https://huggingface.co/datasets/hamzas/nba-games).

## Pages

1. `Home_Page.py` — project overview.
2. `pages/2_NBA_Data_Dashboard.py` — five visual analyses of historical team performance.
3. `pages/3_Courtside_Chatbot.py` — original Lab 3 strategy conversation chatbot (no data tools).
4. `pages/4_Agent.py` — separate Lab 4 chatbot that uses four Python data tools, remembers chat, and displays its tool-call steps and results.

## Lab 4 tools

- `nba_agent_tools.py` → `get_team_season_stats`, `compare_win_loss_stats`
- `nba_extra_tools.py` → `find_coaching_gaps`, `compare_home_away`

All four tools use the same bundled `data/games.csv` and `data/teams.csv` and return small dictionaries rather than entire datasets. The new page displays both the raw calls/returns and charts/tables/metrics. Try 2021 and the Boston Celtics for demonstrations. Historic records may include postseason games.

### AI assistance disclosure

ChatGPT generated or helped revise the Lab 4 Python agent page and four tools. These files contain source comments identifying that contribution. **The written Lab 4 PDF restricts AI assistance to the two extra tools, and says the two data-processing functions and other lab code must be written by students.** The user indicated their instructor subsequently authorized full AI-authored code in class; confirm that the instructor's explicit permission applies to these files before submitting them. Understand every function and test its outputs, as required by the quiz.

## Local setup

1. Open the `WebDevLabs3_4/` folder in VS Code.
2. Install Python requirements: `python -m pip install -r requirements.txt`
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, and replace the placeholder with your own private Gemini API key. Never commit this secret file.
4. Run `streamlit run Home_Page.py`.
5. Open each page from the Streamlit sidebar. Try the following on the Lab 4 page:
   - "What were the Boston Celtics' average points and win rate in 2021?"
   - "Compare Boston's assists in wins and losses in 2021."
   - "Which Celtics box score metrics were below league average in 2021?"
   - "Compare the Golden State Warriors at home versus away in 2021."
   - "What about at home?" (follow-up after a question about a team)
   - "What about a team that doesn't exist?"
6. Expand **How the agent answered** and verify calls, arguments, and returns appear; inspect metrics/tables/charts below.
7. Click **Clear agent conversation** and verify prior chat is removed.
8. Confirm your Lab 3 dashboard and chatbot still work.

The agent uses Pydantic AI model `google-gla:gemini-2.5-flash`. If your account cannot access it, replace the model ID with a Gemini model actually available to your API key. Because a live API key is not bundled, actual Gemini responses require your own runtime test.

## Deploy to existing Streamlit Community Cloud app

1. Commit changed files and data to the GitHub repository associated with `https://nbastrategylab.streamlit.app/`. Include `requirements.txt` and exclude `.streamlit/secrets.toml` (the `.gitignore` already excludes it).
2. In Streamlit Community Cloud, open the app's settings and add `GOOGLE_API_KEY = "..."` under **Secrets**. Keep the value private.
3. Reboot/redeploy the app if it doesn't automatically update, then open **every page** from an incognito browser session to confirm the app is publicly accessible.
4. Confirm your private `secrets.toml` and any API credentials were not committed to GitHub.

## Submit and demo

- Complete the Canvas Lab 04: Prompting GenAI for Coding quiz (5 pts).
- Confirm all four tools, separate chatbot page, memory, error handling, result display, and existing Lab 3 pages work (AI agent page demo: 65 pts).
- Be ready to explain tool type hints/docstrings, the calculation formulas, tool-call message parts, dataset limitations, and handling invalid input (demo questions: 30 pts).
- Show nontrivial `st.columns`, `st.container`, `st.tabs`, `st.metric`, and `st.bar_chart` usage (TA-awarded extra credit: up to 10 pts).
- Submit the **whole project folder ZIP**, plus the public Streamlit URL to Gradescope; add the partner to the group submission. Check Canvas for due date and demo signup. Only one team submission is required.

## Security / scope

- A real Gemini key is *not* bundled in this public-safe ZIP; use your private key locally and in Cloud Secrets.
- Do not show API keys in prompts, logs, or GitHub.
- Historical NBA game-level data are not the same as live game scores, per-player data, or a causal model of wins.
