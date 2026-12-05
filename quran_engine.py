import json
from services.text_matching import topic_score, text_score

with open("data/quran.json", encoding="utf-8") as f:
    quran = json.load(f)


def search_quran(query):
    results = []
    for verse in quran:
        topic_relevance = topic_score(query, verse.get("topic", ""))
        text_relevance = text_score(query, verse.get("topic", "") + " " + verse.get("text", ""))
        if topic_relevance >= 50 or text_relevance >= 50:
            results.append((max(topic_relevance, text_relevance), verse))
    results.sort(key=lambda item: item[0], reverse=True)
    return [
        {"surah": verse["surah"], "ayah": verse["ayah"], "text": verse["text"]}
        for _, verse in results[:3]
    ]
