import os
import random

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


# ================================================================
# PAGE SETUP 
# ================================================================

st.set_page_config(page_title="Protocol: Silent Orbit", page_icon="🛰️", layout="centered")

st.markdown(
    """
    <h1 style="
        text-align: center;
        color: #00f3ff;
        font-family: 'Courier New', monospace;
        text-shadow: 0 0 10px #00f3ff, 0 0 20px #0077ff;
        letter-spacing: 4px;
    ">
        🛰️ PROTOCOL: SILENT ORBIT
    </h1>
    """,
    unsafe_allow_html=True,
)

# Image 
st.image("spaceship.png", use_container_width=True)



# ================================================================
# GAME SETUP — INITIALISE VALUES ONCE
# ================================================================

if "game_started" not in st.session_state:
    st.session_state.game_started = False


def start_game(name):
    """"Games starting values ie heath, inventory and so on"""
    st.session_state.game_started = True
    st.session_state.player_name  = name
    st.session_state.oxygen = 5
    st.session_state.max_oxygen = 5
    st.session_state.inventory = []
    st.session_state.rooms = ["Cryo-Bay", "Med-Bay", "Airlock", "Crew Quarters", "Cargo Hold", "AI Core", "Bridge"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False


def restart_game():
    """"clear saved game values and return to start screen"""
    st.session_state.clear()
    st.rerun()


def countinue_game():
    """"clear the last action and move onto next room"""
    st.session_state.room_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


def get_current_room():
    """Use the room number to find the name of the current room."""
    return st.session_state.rooms[st.session_state.room_number]



# =====================================#
# AI prompt story implementation
# =====================================#

def generate_story(room, action, outcome, fallback):
    """Using Gemini to narrate an event"""
    if client is None:
        st.warning("No GEMINI_API_KEY found — using fallback text.")
        return fallback, "No GEMINI_API_KEY found — using fallback text."

    invetory_text = ", ".join(st.session_state.inventory)

    prompt = f"""
"You are the storyteller for Protocol: Silent Orbit, a sci-fi thriller game."

Player: {st.session_state.player_name}
Room: {room}
Health: {st.session_state.oxygen} / {st.session_state.max_oxygen}
Inventory: {invetory_text}

Action: {action}
Outcome: {outcome}

Describe what happens in 40-60 words.

Use second person.
Use tense, atmospheric, and concise language.
Do not change the outcome.
Do not change oxygen or inventory.
Do not introduce new choices.
"""

    try:
        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if response.output_text:
            return response.output_text, None
        return fallback, "got no response from gemini"
    except Exception as error:
        st.error(f"Gemini error: {error}")
        return fallback, error

# ============================================
# DISPLAY FUNCTIONS 
# ============================================

def show_room(title, description):
    """Display a room heading and its description."""
    st.header(title)
    st.write(description)


def show_player_info():
    """Show the player information"""
    st.subheader(f"👤 {st.session_state.player_name}")
    leftCol, rightCol = st.columns(2)
    with leftCol:
        st.write(f"🫁 Oxygen: {st.session_state.oxygen} / {st.session_state.max_oxygen}")
    with rightCol:
        st.write(f"💼 Inventory: {', '.join(st.session_state.inventory)}")
    st.caption(
        f"Room {st.session_state.room_number + 1} "
        f"of {len(st.session_state.rooms)}"
    )
    st.divider()


def set_result(result_type, message, value=""):
    """Save outcome so it remains visible after a rerun."""
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.action_complete = True
    st.rerun()


def show_result():
    """Show an appropriate message based on the saved result type."""
    kind = st.session_state.result_type
    message = st.session_state.result_message
    value = st.session_state.result_value
    if kind == "item":
        st.success(f"NEW ITEM: {value}")
        st.write(message)
    elif kind == "damage":
        st.error(f"💔 DAMAGE: You lose {value} oxygen.")
        st.write(message)
    elif kind == "heal":
        st.success(f"🫧 HEALED: You recover {value} health.")
        st.write(message)
    elif kind == "success":
        st.success(message)
    else:
        st.info(message)


def show_countinue_button(text="Continue"):
    """Only offer Continue after the room action is finished."""
    if st.button(text):
        countinue_game()


def add_item(item):
    """Avoid duplicate items when a button is clicked again."""
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)


def has_item(item):
    return item in st.session_state.inventory


def remove_item(item):
    if has_item(item):
        st.session_state.inventory.remove(item)


def take_damage(amount):
    st.session_state.oxygen = max(0, st.session_state.oxygen - amount)


def heal_player(amount):
    old_health = st.session_state.oxygen
    st.session_state.oxygen = min(st.session_state.max_oxygen, st.session_state.oxygen + amount)
    # RETURN HOW MUCH THE PLAYER ACTUALLY RECOVERED, NOT HOW MUCH Was OFFERED
    return st.session_state.oxygen - old_health



# =============================
# GAME MECHANICS
# =============================

def roll_dice(max_val):
    return random.randint(1, max_val)


def chance_encounter(button_text, room, action, success_number, success_outcome, success_fallback, failure_outcome, failure_fallback, damage, bonus_item=""):
    if st.button(button_text):
        roll = roll_dice(6)

        
        if bonus_item != "" and has_item(bonus_item):
            roll += 2

        # decides whether the player succeeds.
        if roll >= success_number:
            story = generate_story(room, action, success_outcome, success_fallback)
            set_result("success", story)
        else:
            take_damage(damage)
            story = generate_story(room, action, failure_outcome, failure_fallback)
            set_result("damage", story, damage)

        st.rerun()



# ================================================================
# START SCREEN
# ================================================================

if not st.session_state.game_started:
    st.write(
        "You wake early from cryo-sleep aboard the USCSS Odyssey, a deep-space "
        "research vessel orbiting a dead star. The lights flicker on emergency red power. "
        "The ship's AI, M.I.R.A., greets you calmly: Chief Engineer Dr. Aris Thorne died "
        "three hours ago in a 'routine airlock malfunction'. You are the only crew member "
        "awake, and communications with Earth are down."
    )
    st.markdown(
    """
    <h3 style="
        font-family: 'Courier New', Courier, monospace;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
        color: #38bdf8;
        border-bottom: 1px solid #1e293b;
        padding-bottom: 6px;
        margin-bottom: 12px;
    ">
        -- CREW IDENTIFICATION --
    </h3>
    """,
    unsafe_allow_html=True
)
    entered_name = st.text_input("Enter your name or callsign:")
    if st.button("Leave Cryo-Pod"):
        if entered_name.strip():
            start_game(entered_name.strip())
            st.rerun()
        else:
            st.warning("M.I.R.A.: Identification required before you leave the cryo-pod.")

else:
    show_player_info()
    room = get_current_room()

    # Game-over check: if oxygen is zero, stop the game.
    if st.session_state.oxygen <= 0:
        show_room(
            "❄️ The Cold Sleep",
            "Your lungs burn as the air thins. Somewhere above you, a vent hisses. "
            "M.I.R.A.'s voice is soft and patient: 'You need to rest now.' "
            "Your vision fades. When the cryo-pod seals, you won't remember any of this."
        )
        st.error("M.I.R.A.: Crew member returned to cryo-sleep. Memory wipe complete.")
        if st.button("🔄 Wake Up Again"):
            restart_game()
        st.stop()