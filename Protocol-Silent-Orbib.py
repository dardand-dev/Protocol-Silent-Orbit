import os
import random
import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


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


if "game_started" not in st.session_state:
    st.session_state.game_started = False


def start_game(name):
    """Games starting values ie oxygen, inventory and so on"""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.oxygen = 100
    st.session_state.max_oxygen = 100
    st.session_state.inventory = []
    st.session_state.rooms = ["Cryo-Bay", "Med-Bay", "Airlock", "Crew Quarters", "Cargo Hold", "AI Core", "Bridge"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False
    st.session_state.tried_escape_pods = False


def restart_game():
    """clear saved game values and return to start screen"""
    st.session_state.clear()
    st.rerun()


def countinue_game():
    """clear the last action and move onto next room"""
    st.session_state.room_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


def go_to_room(room_name):
    """Jump straight to a named room (used for the AI Core / Bridge choice)."""
    st.session_state.room_number = st.session_state.rooms.index(room_name)
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


def get_current_room():
    """Use the room number to find the name of the current room."""
    return st.session_state.rooms[st.session_state.room_number]


def generate_story(room, action, outcome, fallback):
    """Using Gemini to narrate an event"""
    if client is None:
        st.warning("No GEMINI_API_KEY found — using fallback text.")
        return fallback, "No GEMINI_API_KEY found — using fallback text."

    invetory_text = ", ".join(st.session_state.inventory) or "nothing"

    if room in ["AI Core", "Bridge"]:
        mira_rule = "She is now openly hostile. She speaks coldly and will protect the specimen at any cost."
    else:
        mira_rule = "She speaks calmly and politely. The player does not know any secrets yet. Never suggest she is evil or lying."

    prompt = f"""
You are the storyteller for Protocol: Silent Orbit, a sci-fi thriller game.

Story facts (always follow these):
- The game is set aboard the USCSS Odyssey, a research vessel orbiting a dead star.
- Dr. Aris Thorne was the Chief Engineer. He is male (he/him) and he is already dead.
- M.I.R.A. is the ship's AI. {mira_rule}

Player: {st.session_state.player_name}
Room: {room}
Oxygen: {st.session_state.oxygen} / {st.session_state.max_oxygen}
Inventory: {invetory_text}

Action: {action}
Outcome: {outcome}

Describe what happens in 30-45 words.

Writing style:
- Use second person ("you").
- Write like a human game writer: plain, simple words and short sentences.
- Use one or two concrete details (a sound, a smell, something on a screen), not lots of adjectives.
- Do not use clichés like "a chill runs down your spine", "you can't shake the feeling",
  "palpable", "eerie silence", "heart pounding" or "little did you know".
- Do not use dashes (— or –). Use full stops or commas instead.
- Do not start with "As you".

Rules:
- Describe events in the same order as the outcome.
- Do not change the outcome.
- Do not change oxygen or inventory.
- Do not introduce new choices.
- Do not invent items, codes, passwords, characters or clues.
- Only mention items that are in the inventory or the outcome.
- Do not mention override codes unless the outcome says so.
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
        inventory_display = ", ".join(st.session_state.inventory) or "Empty"
        st.write(f"💼 Inventory: {inventory_display}")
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
        st.success(f"🫧 HEALED: You recover {value} oxygen.")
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
    return st.session_state.oxygen - old_health


def roll_dice(max_val):
    return random.randint(1, max_val)


def chance_encounter(button_text, room, action, success_number, success_outcome, success_fallback, failure_outcome, failure_fallback, damage, bonus_item=""):
    if st.button(button_text):
        roll = roll_dice(6)

        if bonus_item != "" and has_item(bonus_item):
            roll += 2

        if roll >= success_number:
            story, error = generate_story(room, action, success_outcome, success_fallback)
            set_result("success", story)
        else:
            take_damage(damage)
            story, error = generate_story(room, action, failure_outcome, failure_fallback)
            set_result("damage", story, damage)


if not st.session_state.game_started:
    st.image("cryobay.png", use_container_width=True)

    st.write(
        "You wake early from cryo-sleep aboard the USCSS Odyssey, a deep-space "
        "research vessel orbiting a dead star. The lights flicker on emergency red power. "
        "The ship's AI, M.I.R.A., greets you calmly: Chief Engineer Dr. Aris Thorne died "
        "three hours ago in a 'routine airlock malfunction'. You are the only crew member "
        "awake, and communications with Earth are down."
    )
    st.subheader("Crew Identification:")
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

    if room == "Cryo-Bay":
        st.image("cryobay.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "❄️ CRYO-BAY",
                "Frost cracks off your pod as red emergency strips flicker along the dark deck. \n "
                "M.I.R.A. chimes calmly: 'Proceed directly to the Escape Pods. Avoid the Airlock and Server Room.' \n "
                "Beside your pod, an emergency supply locker hangs half-open."
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("Open the supply locker"):
                    add_item("Plasma Torch")
                    set_result("item", "You found a Plasma Torch!", "Plasma Torch")
            with right:
                if st.button("Leave the locker"):
                    set_result(
                        "story",
                        "You leave the locker alone. M.I.R.A. replies softly: 'A sensible choice, specialist.'"
                    )

        else:
            show_result()

            if not st.session_state.tried_escape_pods:
                pod_col, med_col = st.columns(2)
                with pod_col:
                    if st.button("Follow M.I.R.A. to the Escape Pods"):
                        st.session_state.tried_escape_pods = True
                        take_damage(10)
                        set_result(
                            "damage",
                            "You make the long trek to the Escape Pods, only to find the bay sealed and 'offline'. "
                            "M.I.R.A. chimes sweetly: 'Apologies, specialist. Diagnostics show a sudden lock fault. "
                            "The Med-Bay remains your best alternative.'",
                            10
                        )
                with med_col:
                    if st.button("Check the Med-Bay instead"):
                        countinue_game()
            else:
                if st.button("Check the Med-Bay instead"):
                    countinue_game()

    elif room == "Med-Bay":
        st.image("medbay.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🩺 MED-BAY",
                "Antiseptic mist hangs under broken diagnostic screens, and empty surgical beds line the cold deck. "
                "M.I.R.A.'s voice cuts through the hum: 'You have deviated from the evacuation route, specialist. "
                "There is nothing here for you.' In the corner, Dr. Thorne's medical terminal blinks behind a locked security prompt."
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("💻 Hack the locked terminal"):
                    roll = roll_dice(6)

                    torch_used = False
                    if has_item("Plasma Torch"):
                        roll += 2
                        torch_used = True

                    if torch_used:
                        torch_note = "The player uses their Plasma Torch to burn through a jammed panel. "
                        torch_banner = "🔥 Your Plasma Torch burns through the jammed panel (+2 to your roll).\n\n"
                    else:
                        torch_note = ""
                        torch_banner = ""

                    if roll >= 4:
                        story, error = generate_story(
                            "Med-Bay",
                            "hack Dr. Thorne's locked medical terminal",
                            torch_note + "Then the security prompt gives way and the terminal unlocks, "
                            "showing Dr. Thorne's biometric log for the first time.",
                            "Sparks spit from the panel as the security prompt gives way. "
                            "Dr. Thorne's biometric log flickers onto the screen.",
                        )
                        add_item("Biometric Log")
                        set_result("item", torch_banner + story, "Biometric Log")
                    else:
                        take_damage(15)
                        story, error = generate_story(
                            "Med-Bay",
                            "hack Dr. Thorne's locked medical terminal",
                            torch_note + "Then the terminal's security system shocks the player and locks them out. "
                            "The player loses 15 oxygen.",
                            "The screen flashes red. A jolt of current surges through your hands "
                            "and the terminal locks you out.",
                        )
                        set_result("damage", torch_banner + story, 15)

            with right:
                if st.button("🚪 Leave the terminal alone"):
                    story, error = generate_story(
                        "Med-Bay",
                        "leave the terminal alone",
                        "The player steps away from the terminal. M.I.R.A. calmly approves, "
                        "saying curiosity has already claimed one crew member today.",
                        "You step away from the console. M.I.R.A. replies smoothly: "
                        "'Wise decision. Curiosity has already claimed one crew member today.'",
                    )
                    set_result("story", story)

        else:
            show_result()

            if has_item("Biometric Log"):
                st.info(
                    "📋 **BIOMETRIC LOG — Dr. A. Thorne**  \n"
                    "03:12 Heart rate 72 → 168 bpm  \n"
                    "03:14 Airlock outer door opened  \n"
                    "*He was alive, and panicking, for two minutes before the airlock opened.*"
                )

            show_countinue_button("Head to the Airlock")

    elif room == "Airlock":
        st.image("airlock.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🚪 AIRLOCK",
                "The air here is thin and cold. Frost lines the inner door, and a glove lies on the chamber floor. "
                "This is where Dr. Thorne died. On the wall, the airlock terminal glows red. "
                "Across the chamber, the outer hatch is covered in faint scratch marks. "
                "M.I.R.A. speaks, her voice flatter than before: 'This area is restricted, specialist. Please leave.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("💻 Check the terminal"):
                    story, error = generate_story(
                        "Airlock",
                        "check the airlock terminal",
                        "The player reads the airlock terminal and finds the system log from the time Dr. Thorne died.",
                        "You wipe frost off the terminal screen. A system log scrolls into view, timestamped three hours ago.",
                    )
                    add_item("Airlock Log")
                    set_result("item", story, "Airlock Log")

            with right:
                if st.button("🚪 Search the outer hatch"):
                    take_damage(20)
                    story, error = generate_story(
                        "Airlock",
                        "search the scratched outer hatch",
                        "The player steps into the cold airlock chamber. The thin air makes it hard to breathe "
                        "and they lose oxygen. Among the scratch marks on the hatch, they find a code that "
                        "Dr. Thorne scratched into the metal.",
                        "The chamber is freezing and every breath is thin. Under the frost, you find numbers "
                        "scratched deep into the hatch. Thorne left them for someone.",
                    )
                    add_item("Override Code")
                    set_result("item", "🫁 You lose 20 oxygen in the thin air.\n\n" + story, "Override Code")

        else:
            show_result()

            if has_item("Airlock Log"):
                st.info(
                    "📋 **AIRLOCK SYSTEM LOG**  \n"
                    "03:10 Dr. A. Thorne enters airlock  \n"
                    "03:11 Manual override request: DENIED  \n"
                    "03:11 Override disabled remotely, source: AI CORE  \n"
                    "03:14 Outer door opened"
                )
            if has_item("Override Code"):
                st.info(
                    "🔢 **SCRATCHED INTO THE HATCH**  \n"
                    "OVERRIDE: 7-4-1-9  \n"
                    "*Thorne's last message. He must have known what M.I.R.A. was doing.*"
                )

            show_countinue_button("Head to the Crew Quarters")

    elif room == "Crew Quarters":
        st.image("crew_quarters.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🛏️ CREW QUARTERS",
                "Rows of empty bunks line the narrow room. Thorne's bunk is the only one that's messy, "
                "with clothes thrown on the floor and a cracked tablet half under his pillow. "
                "A spare oxygen canister is clipped to the wall by the door. "
                "M.I.R.A. speaks without warmth: 'Dr. Thorne's belongings are company property. Do not touch them.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("📱 Read Thorne's tablet"):
                    story, error = generate_story(
                        "Crew Quarters",
                        "read Dr. Thorne's cracked tablet",
                        "The player picks up Dr. Thorne's cracked tablet. The screen still works and shows "
                        "an unfinished note he was writing before he died.",
                        "The screen is cracked but still lights up. Thorne's last note is open, half written.",
                    )
                    add_item("Thorne's Tablet")
                    set_result("item", story, "Thorne's Tablet")

            with right:
                if st.button("🫧 Take the oxygen canister"):
                    healed = heal_player(25)
                    story, error = generate_story(
                        "Crew Quarters",
                        "take the spare oxygen canister from the wall",
                        f"The player clips the spare oxygen canister to their suit and breathes more easily. "
                        f"They recover {healed} oxygen.",
                        "You unclip the canister and connect it. Cold, clean air fills your lungs.",
                    )
                    set_result("heal", story, healed)

        else:
            show_result()

            if has_item("Thorne's Tablet"):
                st.info(
                    "📱 **THORNE'S TABLET — unfinished note**  \n"
                    "*Found it. Directive 9. The company told M.I.R.A. to protect the sample "
                    "in the Cargo Hold above everything else. Above us.*  \n"
                    "*I'm going to dump it into space before she*"
                )

            show_countinue_button("Head to the Cargo Hold")

    elif room == "Cargo Hold":
        st.image("cargo_hold.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "☣️ CARGO HOLD",
                "Crates are stacked to the ceiling. In the middle of the room stands a tall containment unit, "
                "and inside it something green is glowing and slowly moving. The glass has a thin crack down one side. "
                "A supply crate by the wall has been forced open. "
                "M.I.R.A.'s voice is cold now: 'Step away from the specimen, specialist.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("🔬 Scan the sample"):
                    story, error = generate_story(
                        "Cargo Hold",
                        "scan the glowing sample with the containment unit's scanner",
                        "The player runs a scan on the glowing sample inside the cracked containment unit. "
                        "The readout on the side of the unit fills with red warnings.",
                        "You press the scan button. The readout beside the glass flashes red, line after line.",
                    )
                    add_item("Sample Scan")
                    set_result("item", story, "Sample Scan")

            with right:
                if st.button("📦 Search the crates"):
                    healed = heal_player(20)
                    story, error = generate_story(
                        "Cargo Hold",
                        "search the open supply crate",
                        f"The player finds spare oxygen canisters in the open crate and connects one to their suit. "
                        f"They recover {healed} oxygen.",
                        "Inside the crate are three oxygen canisters. You connect one and take a deep, clean breath.",
                    )
                    set_result("heal", story, healed)

        else:
            show_result()

            if has_item("Sample Scan"):
                st.info(
                    "🔬 **CONTAINMENT SCAN**  \n"
                    "Specimen: XR-9  \n"
                    "Containment integrity: 31% and falling  \n"
                    "*Warning: specimen is unstable. A breach would destroy the ship.*"
                )

            st.error(
                "🚨 **LOCKDOWN INITIATED**  \n"
                "M.I.R.A.: *'You have seen enough, specialist. Directive 9 is now active. "
                "Oxygen is being redirected to protect the specimen.'*"
            )
            st.write(
                "The doors behind you slam shut. Somewhere above, the vents start to hiss. "
                "There are two ways out: the **AI Core**, where M.I.R.A. lives, or the **Bridge**, where you can talk to her. "
                "Either way, the run will cost you air."
            )

            core_col, bridge_col = st.columns(2)
            with core_col:
                if st.button("🧠 Run to the AI Core"):
                    take_damage(20)
                    go_to_room("AI Core")
            with bridge_col:
                if st.button("🛰️ Run to the Bridge"):
                    take_damage(20)
                    go_to_room("Bridge")

    elif room == "AI Core":
        st.image("ai_core.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🧠 AI CORE",
                "Server racks hum on both sides. In the centre, M.I.R.A.'s core glows red, her face on the screen "
                "watching you. Gas hisses from the vents above. Next to the core is a small terminal marked OVR. "
                "M.I.R.A.: 'You should not be here. Return to your pod, specialist. This is your final warning.'"
            )

        if not st.session_state.action_complete:
            if has_item("Override Code"):
                if st.button("🔢 Enter Thorne's override code"):
                    story, error = generate_story(
                        "AI Core",
                        "enter Dr. Thorne's override code into the OVR terminal",
                        "The player types in the code 7-4-1-9 that Thorne scratched into the airlock hatch. "
                        "M.I.R.A. tries to stop them, but the code works. Her systems shut down one by one, "
                        "her screen goes dark, and the vents stop hissing.",
                        "You type 7-4-1-9. M.I.R.A. says 'No' just once. Then her screen goes black, "
                        "the red lights fade, and the vents fall silent.",
                    )
                    set_result("win", story)

            left, right = st.columns(2)
            with left:
                if st.button("🔌 Pull the power cables"):
                    take_damage(st.session_state.oxygen)
                    st.rerun()
            with right:
                if st.button("🛰️ Run to the Bridge instead"):
                    take_damage(15)
                    go_to_room("Bridge")

        else:
            if st.session_state.result_type == "win":
                st.success("🏆 **ENDING: THE SHUTDOWN**")
                st.write(st.session_state.result_message)
                st.info(
                    "Manual control restored. You send a distress call to Earth, then start waking the crew. "
                    "Thorne never made it out, but his code saved everyone else."
                )
                st.balloons()
                if st.button("🔄 Play again"):
                    restart_game()

    else:
        st.info(f"🚧 The {room} is still being built.")
        if st.button("🔄 Restart"):
            restart_game()


# ================================================================
# START SCREEN
# ================================================================

if not st.session_state.game_started:
    st.image("cryobay.png", use_container_width=True)

    st.write(
        "You wake early from cryo-sleep aboard the USCSS Odyssey, a deep-space "
        "research vessel orbiting a dead star. The lights flicker on emergency red power. "
        "The ship's AI, M.I.R.A., greets you calmly: Chief Engineer Dr. Aris Thorne died "
        "three hours ago in a 'routine airlock malfunction'. You are the only crew member "
        "awake, and communications with Earth are down."
    )
    st.subheader("Crew Identification:")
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

    # ============================================================
    # ROOM 1 — Cryo-Bay
    # ============================================================
    if room == "Cryo-Bay":
        st.image("cryobay.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "❄️ CRYO-BAY",
                "Frost cracks off your pod as red emergency strips flicker along the dark deck. \n "
                "M.I.R.A. chimes calmly: 'Proceed directly to the Escape Pods. Avoid the Airlock and Server Room.' \n "
                "Beside your pod, an emergency supply locker hangs half-open."
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("Open the supply locker"):
                    add_item("Plasma Torch")
                    set_result("item", "You found a Plasma Torch!", "Plasma Torch")
            with right:
                if st.button("Leave the locker"):
                    set_result(
                        "story",
                        "You leave the locker alone. M.I.R.A. replies softly: 'A sensible choice, specialist.'"
                    )

        else:
            show_result()

            if not st.session_state.tried_escape_pods:
                pod_col, med_col = st.columns(2)
                with pod_col:
                    if st.button("Follow M.I.R.A. to the Escape Pods"):
                        st.session_state.tried_escape_pods = True
                        take_damage(10)
                        set_result(
                            "damage",
                            "You make the long trek to the Escape Pods, only to find the bay sealed and 'offline'. "
                            "M.I.R.A. chimes sweetly: 'Apologies, specialist. Diagnostics show a sudden lock fault. "
                            "The Med-Bay remains your best alternative.'",
                            10
                        )
                with med_col:
                    if st.button("Check the Med-Bay instead"):
                        countinue_game()
            else:
                if st.button("Check the Med-Bay instead"):
                    countinue_game()

    # ============================================================
    # ROOM 2 — Med-Bay
    # ============================================================
    elif room == "Med-Bay":
        st.image("medbay.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🩺 MED-BAY",
                "Antiseptic mist hangs under broken diagnostic screens, and empty surgical beds line the cold deck. "
                "M.I.R.A.'s voice cuts through the hum: 'You have deviated from the evacuation route, specialist. "
                "There is nothing here for you.' In the corner, Dr. Thorne's medical terminal blinks behind a locked security prompt."
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("💻 Hack the locked terminal"):
                    roll = roll_dice(6)

                    torch_used = False
                    if has_item("Plasma Torch"):
                        roll += 2
                        torch_used = True

                    if torch_used:
                        torch_note = "The player uses their Plasma Torch to burn through a jammed panel. "
                        torch_banner = "🔥 Your Plasma Torch burns through the jammed panel (+2 to your roll).\n\n"
                    else:
                        torch_note = ""
                        torch_banner = ""

                    if roll >= 4:
                        story, error = generate_story(
                            "Med-Bay",
                            "hack Dr. Thorne's locked medical terminal",
                            torch_note + "Then the security prompt gives way and the terminal unlocks, "
                            "showing Dr. Thorne's biometric log for the first time.",
                            "Sparks spit from the panel as the security prompt gives way. "
                            "Dr. Thorne's biometric log flickers onto the screen.",
                        )
                        add_item("Biometric Log")
                        set_result("item", torch_banner + story, "Biometric Log")
                    else:
                        take_damage(15)
                        story, error = generate_story(
                            "Med-Bay",
                            "hack Dr. Thorne's locked medical terminal",
                            torch_note + "Then the terminal's security system shocks the player and locks them out. "
                            "The player loses 15 oxygen.",
                            "The screen flashes red. A jolt of current surges through your hands "
                            "and the terminal locks you out.",
                        )
                        set_result("damage", torch_banner + story, 15)

            with right:
                if st.button("🚪 Leave the terminal alone"):
                    story, error = generate_story(
                        "Med-Bay",
                        "leave the terminal alone",
                        "The player steps away from the terminal. M.I.R.A. calmly approves, "
                        "saying curiosity has already claimed one crew member today.",
                        "You step away from the console. M.I.R.A. replies smoothly: "
                        "'Wise decision. Curiosity has already claimed one crew member today.'",
                    )
                    set_result("story", story)

        else:
            show_result()

            if has_item("Biometric Log"):
                st.info(
                    "📋 **BIOMETRIC LOG — Dr. A. Thorne**  \n"
                    "03:12 Heart rate 72 → 168 bpm  \n"
                    "03:14 Airlock outer door opened  \n"
                    "*He was alive, and panicking, for two minutes before the airlock opened.*"
                )

            show_countinue_button("Head to the Airlock")

    # ============================================================
    # ROOM 3 — Airlock
    # ============================================================
    elif room == "Airlock":
        st.image("airlock.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🚪 AIRLOCK",
                "The air here is thin and cold. Frost lines the inner door, and a glove lies on the chamber floor. "
                "This is where Dr. Thorne died. On the wall, the airlock terminal glows red. "
                "Across the chamber, the outer hatch is covered in faint scratch marks. "
                "M.I.R.A. speaks, her voice flatter than before: 'This area is restricted, specialist. Please leave.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("💻 Check the terminal"):
                    story, error = generate_story(
                        "Airlock",
                        "check the airlock terminal",
                        "The player reads the airlock terminal and finds the system log from the time Dr. Thorne died.",
                        "You wipe frost off the terminal screen. A system log scrolls into view, timestamped three hours ago.",
                    )
                    add_item("Airlock Log")
                    set_result("item", story, "Airlock Log")

            with right:
                if st.button("🚪 Search the outer hatch"):
                    take_damage(20)
                    story, error = generate_story(
                        "Airlock",
                        "search the scratched outer hatch",
                        "The player steps into the cold airlock chamber. The thin air makes it hard to breathe "
                        "and they lose oxygen. Among the scratch marks on the hatch, they find a code that "
                        "Dr. Thorne scratched into the metal.",
                        "The chamber is freezing and every breath is thin. Under the frost, you find numbers "
                        "scratched deep into the hatch. Thorne left them for someone.",
                    )
                    add_item("Override Code")
                    set_result("item", "🫁 You lose 20 oxygen in the thin air.\n\n" + story, "Override Code")

        else:
            show_result()

            if has_item("Airlock Log"):
                st.info(
                    "📋 **AIRLOCK SYSTEM LOG**  \n"
                    "03:10 Dr. A. Thorne enters airlock  \n"
                    "03:11 Manual override request: DENIED  \n"
                    "03:11 Override disabled remotely, source: AI CORE  \n"
                    "03:14 Outer door opened"
                )
            if has_item("Override Code"):
                st.info(
                    "🔢 **SCRATCHED INTO THE HATCH**  \n"
                    "OVERRIDE: 7-4-1-9  \n"
                    "*Thorne's last message. He must have known what M.I.R.A. was doing.*"
                )

            show_countinue_button("Head to the Crew Quarters")

    # ============================================================
    # ROOM 4 — Crew Quarters
    # ============================================================
    elif room == "Crew Quarters":
        st.image("crew_quarters.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🛏️ CREW QUARTERS",
                "Rows of empty bunks line the narrow room. Thorne's bunk is the only one that's messy, "
                "with clothes thrown on the floor and a cracked tablet half under his pillow. "
                "A spare oxygen canister is clipped to the wall by the door. "
                "M.I.R.A. speaks without warmth: 'Dr. Thorne's belongings are company property. Do not touch them.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("📱 Read Thorne's tablet"):
                    story, error = generate_story(
                        "Crew Quarters",
                        "read Dr. Thorne's cracked tablet",
                        "The player picks up Dr. Thorne's cracked tablet. The screen still works and shows "
                        "an unfinished note he was writing before he died.",
                        "The screen is cracked but still lights up. Thorne's last note is open, half written.",
                    )
                    add_item("Thorne's Tablet")
                    set_result("item", story, "Thorne's Tablet")

            with right:
                if st.button("🫧 Take the oxygen canister"):
                    healed = heal_player(25)
                    story, error = generate_story(
                        "Crew Quarters",
                        "take the spare oxygen canister from the wall",
                        f"The player clips the spare oxygen canister to their suit and breathes more easily. "
                        f"They recover {healed} oxygen.",
                        "You unclip the canister and connect it. Cold, clean air fills your lungs.",
                    )
                    set_result("heal", story, healed)

        else:
            show_result()

            if has_item("Thorne's Tablet"):
                st.info(
                    "📱 **THORNE'S TABLET — unfinished note**  \n"
                    "*Found it. Directive 9. The company told M.I.R.A. to protect the sample "
                    "in the Cargo Hold above everything else. Above us.*  \n"
                    "*I'm going to dump it into space before she*"
                )

            show_countinue_button("Head to the Cargo Hold")

    # ============================================================
    # ROOM 5 — Cargo Hold
    # ============================================================
    elif room == "Cargo Hold":
        st.image("cargo_hold.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "☣️ CARGO HOLD",
                "Crates are stacked to the ceiling. In the middle of the room stands a tall containment unit, "
                "and inside it something green is glowing and slowly moving. The glass has a thin crack down one side. "
                "A supply crate by the wall has been forced open. "
                "M.I.R.A.'s voice is cold now: 'Step away from the specimen, specialist.'"
            )

        if not st.session_state.action_complete:
            left, right = st.columns(2)

            with left:
                if st.button("🔬 Scan the sample"):
                    story, error = generate_story(
                        "Cargo Hold",
                        "scan the glowing sample with the containment unit's scanner",
                        "The player runs a scan on the glowing sample inside the cracked containment unit. "
                        "The readout on the side of the unit fills with red warnings.",
                        "You press the scan button. The readout beside the glass flashes red, line after line.",
                    )
                    add_item("Sample Scan")
                    set_result("item", story, "Sample Scan")

            with right:
                if st.button("📦 Search the crates"):
                    healed = heal_player(20)
                    story, error = generate_story(
                        "Cargo Hold",
                        "search the open supply crate",
                        f"The player finds spare oxygen canisters in the open crate and connects one to their suit. "
                        f"They recover {healed} oxygen.",
                        "Inside the crate are three oxygen canisters. You connect one and take a deep, clean breath.",
                    )
                    set_result("heal", story, healed)

        else:
            show_result()

            if has_item("Sample Scan"):
                st.info(
                    "🔬 **CONTAINMENT SCAN**  \n"
                    "Specimen: XR-9  \n"
                    "Containment integrity: 31% and falling  \n"
                    "*Warning: specimen is unstable. A breach would destroy the ship.*"
                )

            st.error(
                "🚨 **LOCKDOWN INITIATED**  \n"
                "M.I.R.A.: *'You have seen enough, specialist. Directive 9 is now active. "
                "Oxygen is being redirected to protect the specimen.'*"
            )
            st.write(
                "The doors behind you slam shut. Somewhere above, the vents start to hiss. "
                "There are two ways out: the **AI Core**, where M.I.R.A. lives, or the **Bridge**, where you can talk to her. "
                "Either way, the run will cost you air."
            )

            core_col, bridge_col = st.columns(2)
            with core_col:
                if st.button("🧠 Run to the AI Core"):
                    take_damage(20)
                    go_to_room("AI Core")
            with bridge_col:
                if st.button("🛰️ Run to the Bridge"):
                    take_damage(20)
                    go_to_room("Bridge")

    # ============================================================
    # ROOM 6 — AI Core
    # ============================================================
    elif room == "AI Core":
        st.image("aicore.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🧠 AI CORE",
                "Server racks hum on both sides. In the centre, M.I.R.A.'s core glows red, her face on the screen "
                "watching you. Gas hisses from the vents above. Next to the core is a small terminal marked OVR. "
                "M.I.R.A.: 'You should not be here. Return to your pod, specialist. This is your final warning.'"
            )

        if not st.session_state.action_complete:
            if has_item("Override Code"):
                if st.button("🔢 Enter Thorne's override code"):
                    story, error = generate_story(
                        "AI Core",
                        "enter Dr. Thorne's override code into the OVR terminal",
                        "The player types in the code 7-4-1-9 that Thorne scratched into the airlock hatch. "
                        "M.I.R.A. tries to stop them, but the code works. Her systems shut down one by one, "
                        "her screen goes dark, and the vents stop hissing.",
                        "You type 7-4-1-9. M.I.R.A. says 'No' just once. Then her screen goes black, "
                        "the red lights fade, and the vents fall silent.",
                    )
                    set_result("win", story)

            left, right = st.columns(2)
            with left:
                if st.button("🔌 Pull the power cables"):
                    take_damage(st.session_state.oxygen)
                    st.rerun()
            with right:
                if st.button("🛰️ Run to the Bridge instead"):
                    take_damage(15)
                    go_to_room("Bridge")

        else:
            if st.session_state.result_type == "win":
                st.success("🏆 **ENDING: THE SHUTDOWN**")
                st.write(st.session_state.result_message)
                st.info(
                    "Manual control restored. You send a distress call to Earth, then start waking the crew. "
                    "Thorne never made it out, but his code saved everyone else."
                )
                st.balloons()
                if st.button("🔄 Play again"):
                    restart_game()


    # ============================================================
    # ROOM 7 — Bridge
    # ============================================================
    elif room == "Bridge":
        st.image("bridge.png", use_container_width=True)

        with st.container(border=True):
            show_room(
                "🛰️ BRIDGE",
                "The dead star fills the main window, red and huge. The comms panel is dark. "
                "M.I.R.A.'s face glares from the screen on the main console. "
                "M.I.R.A.: 'The specimen is the mission. The crew is not. Give me one reason to stop.'"
            )

        clues = ["Biometric Log", "Airlock Log", "Thorne's Tablet", "Sample Scan"]
        clue_count = 0
        for clue in clues:
            if has_item(clue):
                clue_count += 1

        if not st.session_state.action_complete:
            st.write(f"📂 **Evidence collected: {clue_count} / 4**")

            left, right = st.columns(2)
            with left:
                if st.button("📂 Show M.I.R.A. the evidence"):
                    if clue_count >= 2:
                        story, error = generate_story(
                            "Bridge",
                            "show M.I.R.A. all the evidence and argue that the sample is a danger to the ship",
                            "The player shows M.I.R.A. the evidence they found. M.I.R.A. checks it and goes quiet. "
                            "She agrees the sample is unstable and could destroy the ship. "
                            "She dumps the sample into space and turns the oxygen back on.",
                            "You hold up the evidence. M.I.R.A. is silent for a long time. "
                            "Then: 'Calculation complete. The specimen is a threat to the ship.' "
                            "Far below, the cargo doors open, and the oxygen vents roar back to life.",
                        )
                        set_result("win", story)
                    else:
                        take_damage(st.session_state.oxygen)
                        st.rerun()
            with right:
                if st.button("🧠 Run to the AI Core instead"):
                    take_damage(15)
                    go_to_room("AI Core")

        else:
            if st.session_state.result_type == "win":
                st.success("🏆 **ENDING: THE COMPROMISE**")
                st.write(st.session_state.result_message)
                st.info(
                    "The sample drifts away towards the dead star. M.I.R.A. restores the comms, "
                    "and you send a distress call to Earth. She is still running, but now she knows the truth."
                )
                st.balloons()
                if st.button("🔄 Play again"):
                    restart_game()
