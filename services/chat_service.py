import re
from datetime import datetime

from database import DB_PATH, get_connection
from ai_engine import ask_groq, handle_greeting
from hadith_engine import search_hadith
from quran_engine import search_quran
from services.query_service import rewrite_query
from services.confidence_service import calculate_confidence
from services.citation_service import get_reference
from services.context_service import has_enough_context
from services.safety_service import validate_response
from services.retrieval_service import retrieve_context
from services.prompt_service import build_prompt
from utils.logger import logger


def _scripture_payload(records, kind):
    """Build source context and citation metadata without presenting excerpts as answers."""
    formatted = []
    references = []
    for record in records:
        if kind == "quran":
            label = record.get("reference") or (
                f"Qur'an {record.get('surah_number', '')}:{record.get('ayah', '')}"
            )
            details = (
                f"Qur'an {record.get('surah')} ({record.get('ayah')}): "
                f"{record.get('text', '')}"
            )
            wording = record.get("text_type", "excerpt_or_paraphrase")
            attribution = record.get(
                "translation_attribution", "Translator not recorded"
            )
        else:
            label = record.get("reference") or (
                f"{record.get('book', 'Hadith')} {record.get('number', '')}"
            )
            details = (
                f"{record.get('book')} ({record.get('number')}): "
                f"{record.get('text', '')}"
            )
            wording = record.get("text_type", "paraphrase")
            attribution = record.get(
                "wording_status", "Wording status not recorded"
            )

        formatted.append(
            f"{details}\nWording: {wording}. {attribution}\nReference: {label}"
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
    conn = get_connection(DB_PATH)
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


def _dedupe_references(references):
    positions = {}
    unique = []
    for reference in references:
        label = str(reference.get("label") or "").strip()
        if not label:
            continue
        key = label.casefold()
        if key not in positions:
            positions[key] = len(unique)
            unique.append(reference)
            continue
        # Prefer a direct scripture record with a source URL over a plain
        # topic-reference string so the UI retains its open-source link.
        index = positions[key]
        existing = unique[index]
        if reference.get("url") and not existing.get("url"):
            unique[index] = reference
    return unique


def _source_label(topic, quran_results, hadith_results, context):
    if quran_results and not hadith_results:
        return "Local Quran excerpt dataset"
    if hadith_results and not quran_results:
        return "Local Hadith summary dataset"
    if quran_results and hadith_results:
        return "Qur'an and Hadith datasets"
    return context[:150] if context else (topic or "Retrieved Islamic knowledge")


def _is_quran_only_query(question):
    """Identify requests explicitly scoped to Quranic evidence, not Hadith."""
    value = (question or "").lower()
    asks_quran = any(
        term in value
        for term in ("quran", "qur'an", "qur’an", "qur an", "verse", "verses", "ayah", "ayat")
    )
    asks_hadith = any(
        term in value
        for term in ("hadith", "hadeeth", "narration", "prophetic report")
    )
    return asks_quran and not asks_hadith


def _is_intentions_hadith_query(question):
    value = (question or "").lower()
    asks_hadith = any(term in value for term in ("hadith", "hadeeth", "narration", "prophetic report"))
    asks_intention = any(term in value for term in ("intention", "intentions", "niyyah", "niyah"))
    return asks_hadith and asks_intention


def process_chat(user_msg, current_user):
    user_msg = rewrite_query(user_msg)
    user_id = current_user["id"]

    greeting = handle_greeting(user_msg)
    if greeting:
        _save_chat_history(user_id, user_msg, greeting, "greeting")
        return {
            "reply": greeting,
            "related_topics": [],
            "references": [],
            "confidence": "100%",
            "source": "Greeting Engine",
        }

    logger.info("Question: %s", user_msg)

    # No reviewed intentions-Hadith record is currently available. Return a
    # clean abstention before any knowledge/Quran/Hadith retrieval can attach
    # unrelated references to either the answer or its footer.
    if _is_intentions_hadith_query(user_msg):
        reply = (
            "I can't verify the Hadith about intentions from the reviewed "
            "sources currently available in this project. I won't guess its "
            "wording, collection number, or attribution. Please consult a "
            "qualified source or scholar for the exact reference."
        )
        _save_chat_history(user_id, user_msg, reply, "abstention")
        return {
            "reply": reply,
            "related_topics": [],
            "references": [],
            "reference": "",
            "confidence": "Insufficient reviewed evidence",
            "source": "No matching reviewed Hadith record",
        }

    session_id = str(user_id)

    follow_up_patterns = (
        r"^how many", r"^why", r"^how", r"^when", r"^where",
        r"^tell me more", r"^explain more", r"^what about",
        r"^its", r"^it's", r"^their", r"^them", r"^that",
        r"^this", r"^those", r"^these",
    )
    is_follow_up = any(
        re.match(pattern, user_msg.lower())
        for pattern in follow_up_patterns
    )

    # Gather all relevant evidence first. Scripture hits supplement, rather than
    # short-circuit, the explanatory knowledge-base answer.
    retrieval = retrieve_context(
        user_msg, session_id, is_follow_up=is_follow_up
    ) or {}
    context_parts = [retrieval.get("context") or ""]
    references = list(retrieval.get("references") or [])
    related = retrieval.get("related") or []
    topic = retrieval.get("topic")
    reference_text = retrieval.get("reference_text") or ""

    quran_results = search_quran(user_msg) or []
    if quran_results:
        scripture_context, scripture_refs = _scripture_payload(
            quran_results, "quran"
        )
        context_parts.append(scripture_context)
        references.extend(scripture_refs)

    # Keep Quran-only requests scoped to Quran evidence; do not attach generic\n    # Hadith topic matches unless the user explicitly asks about Hadith too.\n    hadith_results = [] if _is_quran_only_query(user_msg) else (search_hadith(user_msg) or [])
    if hadith_results:
        scripture_context, scripture_refs = _scripture_payload(
            hadith_results, "hadith"
        )
        context_parts.append(scripture_context)
        references.extend(scripture_refs)

    if reference_text:
        references.extend(
            {"label": item.strip(), "type": "knowledge"}
            for item in reference_text.split(";")
            if item.strip()
        )

    context = "\n\n".join(part for part in context_parts if part.strip())

    if not has_enough_context(context):
        reply = (
            "Sorry, I couldn't find authentic Islamic knowledge "
            "or enough supporting evidence to answer this question reliably."
        )
        _save_chat_history(user_id, user_msg, reply, "abstention")
        return {
            "reply": reply,
            "related_topics": related,
            "references": [],
            "confidence": "Insufficient evidence",
            "source": "Knowledge Base and scripture search",
        }

    prompt = build_prompt(user_msg, context)
    try:
        reply = ask_groq(prompt)
    except Exception:
        logger.exception("Answer generation failed")
        # Preserve the retrieved evidence when the model provider is unavailable.
        # This is explicitly labelled as source material, not presented as a
        # generated explanation or verbatim translation.
        reply = (
            "I found these relevant source excerpts, but answer generation is "
            "temporarily unavailable. The wording and attribution notes below "
            "are part of the retrieved source records.\n\n" + context
        )
        _save_chat_history(user_id, user_msg, reply, "source_fallback")
        return {
            "reply": reply,
            "related_topics": related,
            "references": _dedupe_references(references),
            "confidence": "Source retrieved; explanation generation unavailable",
            "source": _source_label(topic, quran_results, hadith_results, context),
        }

    if not isinstance(reply, str) or not reply.strip() or not validate_response(reply):
        reply = (
            "I found relevant sources, but could not safely verify the generated "
            "answer. Please consult the cited sources directly."
        )

    references = _dedupe_references(references)
    # Preserve the legacy single-reference field for older clients while also
    # returning structured source cards to the current frontend.
    if not reference_text and topic:
        reference_text = get_reference(topic)
    if not references and reference_text:
        references = [
            {"label": item.strip(), "type": "knowledge"}
            for item in reference_text.split(";")
            if item.strip()
        ]

    logger.info("Answer generated for topic: %s", topic or "scripture retrieval")
    confidence = calculate_confidence(context)
    _save_chat_history(user_id, user_msg, reply, "knowledge")

    return {
        "reply": reply,
        "related_topics": related,
        "references": references,
        "reference": reference_text or (references[0] if len(references) == 1 else ""),
        "confidence": confidence,
        "source": _source_label(topic, quran_results, hadith_results, context),
    }
