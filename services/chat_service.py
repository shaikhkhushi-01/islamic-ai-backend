import sqlite3
from datetime import datetime

from database import DB_PATH
from ai_engine import ask_groq, handle_greeting
from hadith_engine import search_hadith
from quran_engine import search_quran
from services.query_service import rewrite_query
from services.search_service import search_database
from services.citation_service import get_reference
from services.confidence_service import calculate_confidence
from services.context_service import has_enough_context
from services.safety_service import validate_response
from services.retrieval_service import retrieve_context
from services.prompt_service import build_prompt
from utils.logger import logger


def _save_history(user_id, question, answer):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO chat_history (user_id, question, answer, intent, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                question,
                answer,
                "knowledge",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )
        conn.commit()
    finally:
        conn.close()


def _source_fallback(context, reason):
    clean_context = (context or "").strip()
    if not clean_context:
        return reason
    return f"{reason}\n\n{clean_context[:1800]}"


def process_chat(user_msg, current_user):
    original_question = str(user_msg or "").strip()
    if not original_question:
        return {
            "reply": "Please ask a question about Islam.",
            "related_topics": [],
            "confidence": "20%",
            "source": "Input validation"
        }

    greeting = handle_greeting(original_question)
    if greeting:
        return {
            "reply": greeting,
            "related_topics": [],
            "references": [],
            "confidence": "85%",
            "source": "Greeting Engine"
        }

    retrieval_query = rewrite_query(original_question)

    quran_results = search_quran(retrieval_query)
    if quran_results:
        verses = "\n\n".join(
            f"📖 {verse['surah']} ({verse['ayah']})\n{verse['text']}"
            for verse in quran_results
        )
        return {
            "reply": verses,
            "related_topics": [],
            "references": [],
            "confidence": "85%",
            "source": "Quran Engine"
        }

    hadith_results = search_hadith(retrieval_query)
    if hadith_results:
        response = "\n\n".join(
            f"📜 {hadith['book']} ({hadith['number']})\n{hadith['text']}"
            for hadith in hadith_results
        )
        return {
            "reply": response,
            "related_topics": [],
            "references": [],
            "confidence": "85%",
            "source": "Hadith Engine"
        }

    logger.info("Question received: %s", original_question)
    session_id = str(current_user["id"])

    retrieval = retrieve_context(retrieval_query, session_id)
    context = (retrieval.get("context") or "").strip()
    related = retrieval.get("related", [])
    topic = retrieval.get("topic")

    if not context:
        result = search_database(retrieval_query, session_id) or {}
        context = (result.get("text") or "").strip()
        related = result.get("related", related)
        topic = result.get("topic", topic)

    if not context:
        return {
            "reply": (
                "I couldn't find a sufficiently relevant entry in my current "
                "knowledge base for this question. Please try rephrasing it, "
                "or ask about Salah, fasting, charity, repentance, Quran or Hadith."
            ),
            "related_topics": [],
            "references": [],
            "confidence": "20%",
            "source": "Knowledge Base"
        }

    if not has_enough_context(context):
        return {
            "reply": (
                "I found a related topic, but the available information is too "
                "brief to give a reliable answer. Please try a more specific question."
            ),
            "related_topics": related,
            "references": [],
            "confidence": "35%",
            "source": "Knowledge Base"
        }

    prompt = build_prompt(original_question, context)
    used_fallback = False

    try:
        reply = ask_groq(prompt)
        if not reply or not str(reply).strip():
            raise ValueError("The language model returned an empty response.")
        reply = str(reply).strip()
    except Exception:
        used_fallback = True
        logger.exception("AI answer generation failed; returning retrieved evidence safely.")
        reply = _source_fallback(
            context,
            "I couldn't generate a summarized answer right now. "
            "Here is the relevant source information:"
        )

    if not used_fallback and not validate_response(reply):
        used_fallback = True
        reply = _source_fallback(
            context,
            "I couldn't verify the generated wording against the retrieved "
            "Islamic evidence. Here is the source information instead:"
        )

    reference = get_reference(topic) if topic else ""
    # A retrieved excerpt is useful, but it is not equivalent to a verified
    # generated answer. Keep its displayed confidence conservative.
    confidence = "55%" if used_fallback else calculate_confidence(context)

    try:
        _save_history(current_user["id"], original_question, reply)
    except Exception:
        logger.exception("Unable to save chat history for user %s", current_user.get("id"))

    return {
        "reply": reply,
        "related_topics": related,
        "reference": reference,
        "confidence": confidence,
        "source": (
            f"Knowledge Base — {topic} (source excerpt)"
            if used_fallback and topic
            else f"Knowledge Base — {topic}" if topic
            else "Knowledge Base"
        )
    }
