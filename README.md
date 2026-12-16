# 🛰️ Protocol: Silent Orbit

An interactive sci-fi mystery game built with **Python**, **Streamlit** and **Gemini AI**.

You wake early from cryo-sleep aboard the research vessel *USCSS Odyssey*, orbiting a dead star.
The ship's AI, **M.I.R.A.**, tells you the Chief Engineer, Dr. Aris Thorne, died in a "routine airlock malfunction".
Explore the ship, collect evidence and manage your oxygen to find out what really happened before it's too late.

**▶️ Play it online:** https://protocolsilentorbit.streamlit.app/

---

## 🎮 How to play

- Enter your name to begin.
- Each room gives you a choice. Your choices affect your **oxygen**, your **inventory** and which **ending** you can reach.
- Watch your oxygen. If it reaches **0**, it's game over.
- Collect clues to uncover the truth about M.I.R.A.

### Rooms
1. Cryo-Bay
2. Med-Bay
3. Airlock
4. Crew Quarters
5. Cargo Hold
6. AI Core
7. Bridge

### Endings
- 🏆 **The Shutdown:** find Thorne's override code and use it in the AI Core.
- 🏆 **The Compromise:** collect enough evidence and convince M.I.R.A. on the Bridge.
- ❄️ **The Cold Sleep:** run out of oxygen and M.I.R.A. wipes your memory.

---

## ✨ Features

- 7 rooms with meaningful choices
- Oxygen system with limits (0–100) that goes up and down
- Inventory system with items and clues
- Dice roll challenge with an item bonus (Plasma Torch +2)
- 3 different endings and a restart option
- Player choice of route (AI Core or Bridge)
- AI narration from Gemini, with fallback text if Gemini is unavailable
- Pixel-art images for every room

**Python decides, Gemini describes:** every outcome (success, failure, oxygen and items) is decided by Python.
Gemini only writes the description. Important clues are fixed text so the AI can't change the story.

---

## 🛠️ Built with

- Python
- Streamlit
- Google Gemini API (`google-genai`)
- python-dotenv

---

## 💻 How to run it on your computer

1. **Clone the repository**

   ```
   git clone https://github.com/dardand-dev/Protocol-Silent-Orbit.git
   cd Protocol-Silent-Orbit
   ```

2. **Install the packages**

   ```
   pip install -r requirements.txt
   ```

3. **Add your Gemini API key.** Create a file called `.env` in the project folder containing:

   ```
   GEMINI_API_KEY=your_key_here
   ```

   ⚠️ Never upload your `.env` file. It is listed in `.gitignore`.

4. **Run the game**

   ```
   streamlit run Protocol-Silent-Orbib.py
   ```

The game still works without an API key. It just uses fallback text instead of AI narration.

---

## 🧪 Testing

I tested every route, including all three endings, restarting, the oxygen limits (0 and 100)
and playing with Gemini switched off. Full testing records, problems found and fixes are in my project portfolio.

---

## 🙏 Credits

- Game design, story and code: Dardan Dauti
- AI narration: Google Gemini

---

*Level 2 Coding – Independent Project · December 2026*
