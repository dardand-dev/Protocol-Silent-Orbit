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

