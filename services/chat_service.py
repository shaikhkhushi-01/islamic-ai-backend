import sqlite3
import re
from datetime import datetime

from database import DB_PATH

from ai_engine import (
    ask_groq,
    handle_greeting
)

from hadith_engine import search_hadith
from quran_engine import search_quran

from services.query_service import rewrite_query
from services.search_service import (
    search_database
)

from services.citation_service import get_reference
from services.confidence_service import calculate_confidence
from services.context_service import has_enough_context
from services.safety_service import validate_response
from services.retrieval_service import retrieve_context
from services.prompt_service import build_prompt

from utils.logger import logger


def _scripture_payload(records, kind):
    """Build explicit, frontend-safe citation metadata for local lookup results."""
    formatted = []
    references = []
    for record in records:
        if kind == "quran":
            label = record.get("reference") or (
                f"Qur'an {record.get('surah_number', '')}:{record.get('ayah', '')}"
            )
            details = (
                f"📖 {record.get('surah')} ({record.get('ayah')})\n"
                f"{record.get('text')}\n"
            )
            wording = record.get("text_type", "excerpt_or_paraphrase")
            attribution = record.get("translation_attribution", "Translator not recorded")
        else:
            label = record.get("reference") or (
                f"{record.get('book', 'Hadith')} {record.get('number', '')}"
            )
            details = (
                f"📜 {record.get('book')} ({record.get('number')})\n"
                f"{record.get('text')}\n"
            )
            wording = record.get("text_type", "paraphrase")
            attribution = record.get("wording_status", "Wording status not recorded")

        formatted.append(
            details + f"\nWording: {wording}. {attribution}"
        )
        references.append({
            "label": label,
            "url": record.get("source_url", ""),
            "type": kind,
            "wording": wording,
            "attribution": attribution,
        })

    return "\n\n".join(formatted), references

 
def _save_chat_history(user_id, question, answer, intent="knowledge"):
    """Persist every completed assistant turn for the authenticated user."""
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            INSERT INTO chat_history
            (user_id, question, answer, intent, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                question,
                answer,
                intent,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def process_chat(user_msg, current_user):

    # =========================
    # Query Rewrite
    # =========================

    user_msg = rewrite_query(user_msg)

    # =========================
    # Greeting
    # =========================

    greeting = handle_greeting(user_msg)

    if greeting:
        _save_chat_history(current_user["id"], user_msg, greeting, "greeting")
        return {
            "reply": greeting,
            "related_topics": [],
            "references": [],
            "confidence": "100%",
            "source": "Greeting Engine"
        }

    # =========================
    # Quran Search
    # =========================

    quran_results = search_quran(user_msg)

    if quran_results:
        reply, references = _scripture_payload(quran_results, "quran")
        _save_chat_history(current_user["id"], user_msg, reply, "quran")
        return {
            "reply": reply,
            "related_topics": [],
            "references": references,
            "confidence": "Retrieved source match; not a correctness probability",
            "source": "Local Quran excerpt dataset"
        }

    # =========================
    # Hadith Search
    # =========================

    hadith_results = search_hadith(user_msg)

    if hadith_results:
        reply, references = _scripture_payload(hadith_results, "hadith")
        _save_chat_history(current_user["id"], user_msg, reply, "hadith")
        return {
            "reply": reply,
            "related_topics": [],
            "references": references,
            "confidence": "Retrieved source match; not an authenticity grade",
            "source": "Local Hadith summary dataset"
        }

    # =========================
    # Logging
    # =========================

    logger.info(f"Question : {user_msg}")

    session_id = str(current_user["id"])

    # =========================
    # Follow-up Detection
    # =========================

    follow_up_patterns = [
        r"^how many", r"^why", r"^how", r"^when", r"^where",
        r"^tell me more", r"^explain more", r"^what about",
        r"^its", r"^it's", r"^their", r"^them", r"^that",
        r"^this", r"^those", r"^these"
    ]

    is_follow_up = any(
        re.match(pattern, user_msg.lower())
        for pattern in follow_up_patterns
    )

    # =========================
    # Retrieval
    # =========================

    retrieval = retrieve_context(
        user_msg,
        session_id,
        is_follow_up=is_follow_up,
    )

    context = retrieval.get("context", "")
    related = retrieval.get("related", [])
    topic = retrieval.get("topic")

    # =========================
    # No Knowledge Found
    # =========================

    if not context:
        reply = (
            "Sorry, I couldn't find authentic Islamic knowledge "
            "related to your question."
        )
        _save_chat_history(current_user["id"], user_msg, reply, "abstention")
        return {
            "reply": reply,
            "related_topics": [],
            "references": [],
            "confidence": "20%",
            "source": "Knowledge Base"
        }

    # =========================
    # Context Validation
    # =========================

    if not has_enough_context(context):
        reply = (
            "Sorry, I couldn't find enough authentic "
            "Islamic evidence to answer this question."
        )
        _save_chat_history(current_user["id"], user_msg, reply, "abstention")
        return {
            "reply": reply,
            "related_topics": related,
            "references": [],
            "confidence": "20%",
            "source": "Knowledge Base"
        }

    # =========================
    # Prompt Engineering
    # =========================

    prompt = build_prompt(user_msg, context)

    # =========================
    # AI Response
    # =========================

    reply = ask_groq(prompt)

    # =========================
    # Hallucination / Safety Guard
    # =========================

    if not validate_response(reply):
        reply = (
            "Sorry, I couldn't verify this response "
            "from authentic Islamic sources."
        )

    logger.info(f"Answer : {reply}")

    # =========================
    # Citation
    # =========================

    reference = get_reference(topic) if topic else ""

    # =========================
    # Confidence
    # =========================

    confidence = calculate_confidence(context)

    # =========================
    # Save Chat History
    # =========================

    _save_chat_history(current_user["id"], user_msg, reply, "knowledge")

    # =========================
    # Final Response
    # =========================

    return {
        "reply": reply,
        "related_topics": related,
        "reference": reference,
        "confidence": confidence,
        "source": context[:150]
    }
