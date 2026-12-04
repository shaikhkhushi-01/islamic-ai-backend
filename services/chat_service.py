import sqlite3
import re
from datetime import datetime

from database import DB_PATH
from ai_engine import ask_groq, handle_greeting
from hadith_engine import search_hadith
from quran_engine import search_quran
from rag_engine import semantic_search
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

    # Use expanded wording for retrieval, but retain the original question
    # for the answer prompt so English/Hinglish language is preserved.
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
    context = retrieval.get("context", "")
    related = retrieval.get("related", [])
    topic = retrieval.get("topic")

    if not context:
        result = search_database(retrieval_query, session_id)
        if result:
            context = result.get("text", "")
            related = result.get("related", [])
            topic = result.get("topic")

    if not context:
        semantic = semantic_search(retrieval_query)
        if semantic:
            context = "\n\n".join(
                f"Topic: {item.get('topic', '')}\n{item.get('text', '')}"
                for item in semantic if isinstance(item, dict)
            )
            if semantic and isinstance(semantic[0], dict):
                topic = semantic[0].get("topic")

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

    try:
        reply = ask_groq(prompt)
        if not reply or not str(reply).strip():
            raise ValueError("The language model returned an empty response.")
        reply = str(reply).strip()
    except Exception:
        logger.exception("AI answer generation failed; returning retrieved evidence safely.")
        # A provider/API outage must not surface as a misleading browser network
        # error or cause the chat request to fail. Return retrieved material only.
        reply = (
            "I couldn't generate a summarized answer right now. "
            "Here is the relevant information retrieved from the knowledge base:\n\n"
            + context[:2500]
        )

    if not validate_response(reply):
        reply = (
            "I couldn't verify the generated wording against the retrieved "
            "Islamic evidence. Here is the source material instead:\n\n"
            + context[:2500]
        )

    reference = get_reference(topic) if topic else ""
    confidence = calculate_confidence(context)

    try:
        _save_history(current_user["id"], original_question, reply)
    except Exception:
        logger.exception("Unable to save chat history for user %s", current_user.get("id"))

    return {
        "reply": reply,
        "related_topics": related,
        "reference": reference,
        "confidence": confidence,
        "source": f"Knowledge Base — {topic}" if topic else "Knowledge Base"
    }
