"""Travel Buddy - Streamlit app version of Travel_Assistant.ipynb.

Run with:  streamlit run app.py
"""
from typing import List

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

MODEL = "gemini-3.1-flash-lite"

SYSTEM_INSTRUCTION = """
You are a travel planning assistant.
Keep responses short and conversational (under 10 sentences).
Ask relevant questions to understand the user's travel preferences.
Do not generate a complete itinerary unless explicitly requested.
"""


# ---------- Pydantic models (same as the notebook) ----------
class DailyPlan(BaseModel):
    day: int = Field(description="The day number, e.g., 1")
    plan: str = Field(description="A detailed paragraph of the itinerary for this day")


class TravelItinerary(BaseModel):
    destination: str = Field(description="The destination city and country, e.g., 'Kyoto, Japan'")
    duration_days: int = Field(description="Strictly the integer number of days, e.g., 4")
    budget_category: str = Field(description="The budget level: Low, Medium, or High")
    activities: List[str] = Field(description="A list of 3 to 5 core activities or themes")
    daily_itinerary: List[DailyPlan] = Field(description="A list containing the detailed plan for each day")


# ---------- Setup ----------
load_dotenv()


@st.cache_resource
def get_client() -> genai.Client:
    return genai.Client()


st.set_page_config(page_title="Travel Buddy", page_icon="✈️", layout="centered")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # Gemini-format memory
if "itinerary" not in st.session_state:
    st.session_state.itinerary = None


def chat(user_message: str) -> str:
    history = st.session_state.chat_history
    history.append({"role": "user", "parts": [{"text": user_message}]})
    response = get_client().models.generate_content(
        model=MODEL,
        contents=history,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    reply = response.text
    history.append({"role": "model", "parts": [{"text": reply}]})
    return reply


def generate_itinerary() -> TravelItinerary:
    response = get_client().models.generate_content(
        model=MODEL,
        contents=st.session_state.chat_history,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TravelItinerary,
        ),
    )
    if response.parsed is not None:
        return response.parsed
    return TravelItinerary.model_validate_json(response.text)


# ---------- Sidebar ----------
with st.sidebar:
    st.header("✈️ Travel Buddy")
    st.write("Chat about your trip, then generate a structured itinerary.")

    has_chat = len(st.session_state.chat_history) > 0
    if st.button("🗺️ Generate itinerary", type="primary", use_container_width=True, disabled=not has_chat):
        with st.spinner("Building your itinerary..."):
            try:
                st.session_state.itinerary = generate_itinerary()
            except Exception as e:
                st.error(f"Error: {e}")

    if st.button("🔄 Start over", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.itinerary = None
        st.rerun()

# ---------- Main: chat ----------
st.title("Travel Buddy")
st.caption("Tell me where you'd like to go.")

for msg in st.session_state.chat_history:
    role = "user" if msg["role"] == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(msg["parts"][0]["text"])

if prompt := st.chat_input("e.g. Jaipur, Rajasthan"):
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                st.markdown(chat(prompt))
            except Exception as e:
                # roll back the unanswered user message so history stays valid
                st.session_state.chat_history.pop()
                st.error(f"Error: {e}")
    st.rerun()  # refresh so the sidebar button becomes enabled

# ---------- Main: itinerary ----------
itin: TravelItinerary | None = st.session_state.itinerary
if itin:
    st.divider()
    st.subheader(f"📍 {itin.destination}")
    c1, c2 = st.columns(2)
    c1.metric("Duration", f"{itin.duration_days} days")
    c2.metric("Budget", itin.budget_category)

    st.markdown("**Highlights**")
    st.markdown("\n".join(f"- {a}" for a in itin.activities))

    for day in itin.daily_itinerary:
        with st.expander(f"Day {day.day}", expanded=day.day == 1):
            st.write(day.plan)

    st.download_button(
        "⬇️ Download JSON",
        data=itin.model_dump_json(indent=2),
        file_name="itinerary.json",
        mime="application/json",
    )
