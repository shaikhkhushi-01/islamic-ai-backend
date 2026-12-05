import os
import re
from groq import Groq
from config import GROQ_API_KEY

groq_client = Groq(api_key=GROQ_API_KEY)
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


# ================= EMOTION =================

def detect_emotion(user_msg):
    words = set(re.findall(r"[a-z]+", (user_msg or "").lower()))

    emotions = {
        "sad": {"sad", "depressed", "lonely"},
        "anxiety": {"stress", "stressed", "tension", "worried", "anxious"},
        "guilt": {"sin", "sins", "haram", "gunah"},
        "anger": {"angry", "rage"},
    }

    for emotion, signals in emotions.items():
        if words & signals:
            return emotion
    return None


# ================= INTENT =================

def detect_intent(text):
    if re.search(r"\\bi feel\\b|\\bstressed\\b|\\bsad\\b|\\bdepressed\\b|\\bdua\\b", text or "", re.I):
        return "spiritual"
    if re.search(r"\\bis .* haram\\b|\\bis .* halal\\b|\\bcan i\\b|\\ballowed\\b", text or "", re.I):
        return "ruling"
    if re.search(r"\\bwhat is\\b|\\bmeaning\\b|\\bexplain\\b|\\btell me about\\b", text or "", re.I):
        return "knowledge"
    return "knowledge"


# ================= GREETINGS =================

def handle_greeting(message):
    msg = (message or "").lower().strip()
    greetings = ["hi", "hello", "assalamualaikum", "salam", "hey"]
    if msg in greetings:
        return (
            "Assalamu Alaikum 😊\n\n"
            "Welcome to Islamic AI.\n"
            "You can ask me about:\n\n"
            "📖 Quran\n"
            "📚 Hadith\n"
            "🤲 Dua\n"
            "🕌 Salah\n"
            "🌙 Ramadan\n"
            "💚 Islamic Guidance"
        )
    return None


# ================= GROQ =================

def ask_groq(prompt):
    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
