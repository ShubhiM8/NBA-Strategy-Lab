# NBA Strategy Lab — CS 1301 Web Dev Lab 3

Built with Streamlit, pandas, Plotly, Pydantic AI, and Google Gemini.

## Pages

- **Home Page:** introduction and methods.
- **NBA Data Dashboard:** five analyses (Winning Formula, Team Comparison, Coaching Issues, Season Trends, Home vs Away).
- **Courtside Chatbot:** remembers conversation, discusses basketball strategy without any data tools (Lab 3 requirement).
- **Lab 4 Agent:** placeholder, not functional until Lab 4.

## Setup

1. Open the `WebDevLabs3_4` folder in VS Code.
2. Install packages: `pip install -r requirements.txt`.
3. Set your free Gemini key in `.streamlit/secrets.toml` as `GOOGLE_API_KEY = "your-key"` (not in GitHub).
4. Run: `streamlit run Home_Page.py`.
5. Open the NBA Data Dashboard in the sidebar. By default, it downloads the two public CSV files from Hugging Face. If that download fails, manually download and upload the files in the page sidebar, or put them in the `data/` folder.
6. Test Courtside Chatbot with two related messages to confirm it remembers the first one.

## Dataset

Source: https://huggingface.co/datasets/hamzas/nba-games

Direct CSVs:
- https://huggingface.co/datasets/hamzas/nba-games/resolve/main/games.csv
- https://huggingface.co/datasets/hamzas/nba-games/resolve/main/teams.csv

The app contains no invented basketball results. It computes averages from the CSV data; the dataset may not cover the current season. `games.csv` and `teams.csv` are each under the assignment's 100 MB limit.

## Deploy to Streamlit Community Cloud

1. Push this folder to GitHub with `.streamlit/secrets.toml` excluded. Do not commit API keys.
2. Deploy using `Home_Page.py` as the main file.
3. In the Streamlit Cloud app settings, add your `GOOGLE_API_KEY` in the Secrets section.
4. Test both the dashboard and the chatbot on the deployed URL.
5. Upload the project ZIP and public app URL to Gradescope; add your partner to the submission.

## Notes

- The published game summary CSV lacks turnovers, shot-location coordinates, and play-by-play data; those analyses are not claimed.
- The Coaching Issues chart uses relative differences from league means, not predictions.
- The Lab 3 chatbot has no data-access tools, deliberately.
- No deployed URL or Gemini API key is included; those require your own accounts.
