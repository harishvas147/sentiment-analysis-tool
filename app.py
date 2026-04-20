# ============================================================
# AI Mood-Based Activity Recommender
# app.py - Main Flask Application
# ============================================================

from flask import Flask, render_template, request, jsonify
from textblob import TextBlob
import pandas as pd
import random
import os
from datetime import datetime

# Initialize the Flask app
app = Flask(__name__)

# ============================================================
# Activity suggestions for each mood category
# ============================================================
ACTIVITIES = {
    "Happy": [
        "Go for a celebratory walk and enjoy the sunshine ☀️",
        "Call a friend and share your good vibes 📞",
        "Start a creative project you've been putting off 🎨",
        "Cook a new recipe and enjoy the process 🍳",
        "Write in a gratitude journal and savour the moment 📖",
        "Dance to your favourite playlist 🎵",
        "Plan a fun outing or weekend trip 🗺️",
    ],
    "Sad": [
        "Watch a comforting movie with a warm blanket 🎬",
        "Write your thoughts in a journal to release emotions ✍️",
        "Take a slow, gentle walk in nature 🌿",
        "Listen to soothing music and just breathe 🎧",
        "Reach out to someone you trust for a chat 💬",
        "Make yourself a cozy cup of tea or hot chocolate ☕",
        "Do a light stretching or yoga session 🧘",
    ],
    "Neutral": [
        "Try learning something new — a language or skill 🌍",
        "Organize your workspace for a fresh start 🗂️",
        "Read a book or interesting article 📚",
        "Take a mindful walk and observe your surroundings 🚶",
        "Sketch, doodle, or do something creative 🖊️",
        "Plan your week ahead with a to-do list 📋",
        "Explore a podcast on a topic you've been curious about 🎙️",
    ],
    "Angry": [
        "Do a vigorous workout to release tension 🏋️",
        "Write a letter you won't send — get it all out ✉️",
        "Practice deep breathing: inhale 4s, hold 4s, exhale 6s 🌬️",
        "Go for a brisk walk or jog outside 🏃",
        "Punch a pillow or try a kickboxing video 🥊",
        "Listen to calming nature sounds 🌊",
        "Try a 5-minute mindfulness meditation 🧘",
    ],
    "Stressed": [
        "Break your tasks into a small, prioritized list 📝",
        "Do a 10-minute guided meditation 🧘",
        "Take a short break and step outside for fresh air 🌱",
        "Practice the 5-4-3-2-1 grounding technique 🖐️",
        "Make a calming herbal tea and breathe slowly ☕",
        "Do gentle yoga or neck/shoulder stretches 🤸",
        "Turn off notifications and enjoy 30 mins of quiet 🔕",
    ],
}

# ============================================================
# CSV file path for storing mood history
# ============================================================
CSV_FILE = "mood_history.csv"

def init_csv():
    """Create the CSV file with headers if it doesn't exist."""
    if not os.path.exists(CSV_FILE):
        df = pd.DataFrame(columns=["Date", "Time", "User Input", "Mood", "Activity"])
        df.to_csv(CSV_FILE, index=False)

def save_to_csv(user_input, mood, activity):
    """Append a new entry to the mood history CSV."""
    now = datetime.now()
    new_row = {
        "Date": now.strftime("%Y-%m-%d"),
        "Time": now.strftime("%H:%M:%S"),
        "User Input": user_input,
        "Mood": mood,
        "Activity": activity,
    }
    df = pd.DataFrame([new_row])
    # Append without writing headers again
    df.to_csv(CSV_FILE, mode="a", header=not os.path.exists(CSV_FILE), index=False)

def detect_mood(text):
    """
    Analyze the sentiment of the input text using TextBlob
    and map it to a mood category.
    """
    text_lower = text.lower()

    # Check for specific keywords first (keyword-based detection)
    angry_keywords = ["angry", "furious", "rage", "hate", "annoyed", "mad", "irritated", "frustrated"]
    stressed_keywords = ["stressed", "overwhelmed", "anxious", "worried", "nervous", "panic", "pressure", "burnout"]
    sad_keywords = ["sad", "depressed", "unhappy", "crying", "lonely", "hopeless", "miserable", "heartbroken"]
    happy_keywords = ["happy", "excited", "great", "amazing", "wonderful", "fantastic", "joyful", "elated", "good"]

    for word in angry_keywords:
        if word in text_lower:
            return "Angry"
    for word in stressed_keywords:
        if word in text_lower:
            return "Stressed"
    for word in sad_keywords:
        if word in text_lower:
            return "Sad"
    for word in happy_keywords:
        if word in text_lower:
            return "Happy"

    # Fall back to TextBlob polarity score
    analysis = TextBlob(text)
    polarity = analysis.sentiment.polarity  # Range: -1.0 (negative) to 1.0 (positive)

    if polarity > 0.3:
        return "Happy"
    elif polarity < -0.4:
        return "Sad"
    elif polarity < -0.1:
        return "Neutral"
    else:
        return "Neutral"

# ============================================================
# Routes
# ============================================================

@app.route("/")
def index():
    """Render the main page."""
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Receive user input, detect mood, suggest activity,
    save to CSV, and return JSON response.
    """
    data = request.get_json()
    user_input = data.get("text", "").strip()

    # Handle empty input
    if not user_input:
        return jsonify({"error": "Please enter how you're feeling!"}), 400

    # Detect mood and pick a random activity
    mood = detect_mood(user_input)
    activity = random.choice(ACTIVITIES[mood])

    # Save to CSV
    save_to_csv(user_input, mood, activity)

    return jsonify({
        "mood": mood,
        "activity": activity,
    })

@app.route("/history")
def history():
    """Return mood history from CSV as JSON."""
    if not os.path.exists(CSV_FILE):
        return jsonify({"history": []})

    df = pd.read_csv(CSV_FILE)
    # Return the last 10 entries, newest first
    recent = df.tail(10).iloc[::-1]
    records = recent.to_dict(orient="records")
    return jsonify({"history": records})

# ============================================================
# Run the app
# ============================================================
if __name__ == "__main__":
    init_csv()  # Ensure CSV exists on startup
    print("🌟 Mood Recommender running at http://127.0.0.1:5000")
    app.run(debug=True)
