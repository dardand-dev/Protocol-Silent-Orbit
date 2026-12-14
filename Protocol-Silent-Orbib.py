import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


# ================================================================
# 1. PAGE SETUP 
# ================================================================


st.set_page_config(page_title="Protocol:Silent Orbit", page_icon="🛰️", layout="centered")
st.title("🛰️Protocol: Silent Orbit")


# ================================================================
# 2. GAME SETUP — INITIALISE VALUES ONCE
# ================================================================

if "game_started" not in st.session_state:
    st.session_state.game_started = False


def start_game(name):
    """"Games starting values ie heath, inventory and so on"""
    st.session_state.game_started = True
    st.session_state.player_name  = name
    st.session_state.health = 5
    st.session_state.max_health = 5
    st.session_state.inventory = []
    st.session_state.rooms = ["Cryo-Bay", "Med-Bay", "Airlock", "Crew Quarters", "Cargo Hold", "AI Core", "Bridge"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False



