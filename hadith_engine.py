import json
from services.text_matching import topic_score, text_score

with open("data/hadith.json", encoding="utf-8") as f:
    hadiths = json.load(f)


def search_hadith(query):
    results = []
    for hadith in hadiths:
        topic_relevance = topic_score(query, hadith.get("topic", ""))
        text_relevance = text_score(query, hadith.get("topic", "") + " " + hadith.get("text", ""))
        if topic_relevance >= 50 or text_relevance >= 50:
            results.append((max(topic_relevance, text_relevance), hadith))
    results.sort(key=lambda item: item[0], reverse=True)
    return results[:3]
