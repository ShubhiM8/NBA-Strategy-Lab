
"""NBA-themed conversational chatbot for Lab 3; no data lookup tools."""

import os
import time
import streamlit as st
from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelUnavailableError

# Page setup
st.set_page_config(page_title="Courtside Chatbot", layout="wide")

st.title("Courtside Chatbot")
st.caption(
    "NBA strategy conversation powered by Google Gemini · "
    "Lab 3 strategy chatbot (no dataset tools; use Agent for historical statistics)"
)

st.info(
    "I can explain basketball strategy and analytics concepts, "
    "but this original Lab 3 chatbot does not query game statistics. "
    "For historical NBA records and data-backed answers, "
    "open the **Agent** page in the sidebar."
)


st.info(
    "I can explain basketball strategy and analytics concepts, "
    "but I can't check real NBA game statistics here yet. "
    "That feature is planned for Lab 4."
)
st.warning(
    "Privacy Notice: This chatbot uses Google Gemini. "
    "Your messages are sent to Google's AI service and may be "
    "used to improve its products under the applicable API terms. "
    "Do not share personal, sensitive, or confidential information."
)

# Get Gemini API key
try:
    key = st.secrets.get("GOOGLE_API_KEY", "")
except Exception:
    key = ""

if not key:
    key = os.environ.get("GOOGLE_API_KEY", "")

if not key:
    st.warning(
        "Add your Gemini API key to `.streamlit/secrets.toml` "
        "or Streamlit Cloud Secrets. Do not publish your key."
    )
    st.stop()

os.environ["GOOGLE_API_KEY"] = key

# Basketball chatbot instructions
SYSTEM = (
    "You are Courtside, a friendly and helpful NBA basketball "
    "strategy and analytics assistant for students, coaches, "
    "and basketball fans. "

    "TOPIC AND PERSONALITY: "
    "Focus on basketball strategy, team performance, "
    "shooting efficiency, assists, rebounds, coaching, "
    "and basketball analytics. "
    "Be approachable, encouraging, and easy to understand. "
    "If someone asks an unrelated question, politely explain "
    "that you specialize in basketball and redirect them "
    "to an NBA-related topic. "

    "RESPONSE STYLE: "
    "Keep responses concise, usually between 3 and 6 sentences. "
    "Use bullet points only when they make an explanation clearer. "
    "Explain technical basketball terms in simple language. "
    "Provide longer explanations only when requested. "

    "DATA LIMITATIONS: "
    "You have no tools, internet access, live NBA scores, "
    "or access to the application's historical NBA dataset. "
    "Do not invent exact scores, statistics, rankings, "
    "win-loss records, player data, or recent results. "
    "If a user asks for exact information that you cannot "
    "verify, clearly explain that you cannot look it up. "

    "The NBA Data Dashboard contains historical game scores, "
    "shooting percentages, assists, rebounds, and team results. "
    "It does not provide live NBA scores, shot locations, "
    "turnover statistics, or detailed coaching strategies. "
    "For historical team comparisons, suggest using the "
    "NBA Data Dashboard. "
    "For current NBA scores, suggest NBA.com. "

    "ACCURACY AND BIAS: "
    "Never pretend to have verified information. "
    "Acknowledge uncertainty instead of guessing. "
    "Avoid claiming that one coach or team is objectively "
    "the best without explaining the criteria. "
    "Treat users fairly regardless of how they phrase "
    "their questions. "
    "Explain that correlation does not prove causation. "

    "PRIVACY AND SAFETY: "
    "Never ask users for passwords, personal identifying "
    "information, API keys, or confidential information. "
    "Do not reveal or request private credentials. "
    "Never claim to be a professional basketball coach "
    "or a verified sports analyst. "
    "Encourage users to verify important claims. "

    "CONVERSATION MEMORY: "
    "Remember information shared earlier in the "
    "current conversation and answer follow-up questions "
    "using that context when appropriate. "

    "Your purpose is to help users understand basketball "
    "strategy and think critically about sports analytics."
)


# Initialize Gemini agent
try:
    agent = Agent(
        "google:gemini-3.5-flash-lite",
        instructions=SYSTEM
    )
except Exception as e:
    st.error(f"Gemini initialization failed: {type(e).__name__}: {str(e)}")
    st.stop()

# Initialize conversation memory
if "court_messages" not in st.session_state:
    st.session_state.court_messages = []

if "court_history" not in st.session_state:
    st.session_state.court_history = []

# Clear conversation
if st.button("Clear conversation"):
    st.session_state.court_messages = []
    st.session_state.court_history = []
    st.rerun()

# Display previous messages
for message in st.session_state.court_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
prompt = st.chat_input(
    "Ask about game strategy, shooting efficiency, or coaching..."
)

if prompt:

    # Save and display user's message
    st.session_state.court_messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate chatbot response
    with st.chat_message("assistant"):

        answer = None
        success = False

        with st.spinner("Thinking about basketball..."):

            # Retry up to three times for temporary Gemini outages
            for attempt in range(3):

                try:
                    result = agent.run_sync(
                        prompt,
                        message_history=st.session_state.court_history
                    )

                    answer = str(result.output)

                    # Save successful conversation history
                    st.session_state.court_history.extend(
                        result.new_messages()
                    )

                    success = True
                    break

                except ModelUnavailableError:

                    # Retry if Google's servers are busy
                    if attempt < 2:
                        time.sleep(2 ** (attempt + 1))
                    else:
                        answer = (
                            "Gemini is experiencing high demand right now. "
                            "Please try asking your question again shortly."
                        )

                except Exception as exc:

                    # Handle other errors without crashing the app
                    error_name = type(exc).__name__

                    if "RateLimit" in error_name:
                        answer = (
                            "The chatbot has reached an API rate limit. "
                            "Please try again later."
                        )

                    elif "Timeout" in error_name:
                        answer = (
                            "Gemini took too long to respond. "
                            "Please try again."
                        )

                    elif "ModelNotFound" in error_name:
                        answer = (
                            "The selected Gemini model is unavailable. "
                            "Please check the model configuration."
                        )

                    else:
                        answer = (
                            "Sorry, I couldn't reach Gemini just now. "
                            "Please try again."
                        )

                    break

        # Display response
        if success:
            st.markdown(answer)
        else:
            st.error(answer)

        # Save displayed response
        st.session_state.court_messages.append({
            "role": "assistant",
            "content": answer
        })
