"""Curated, repeatable knowledge refresh for core Islamic practices."""
import database


CORE_KNOWLEDGE = {
    "prayer": {
        "content": "Muslims are commanded to establish the five daily prayers at appointed times.",
        "type": "knowledge",
        "detailed": """WHY DO MUSLIMS PRAY FIVE TIMES A DAY?

Muslims perform five daily salah because Allah prescribed prayer at appointed times. The Qur'an states that prayer is prescribed for believers at specific times (Qur'an 4:103) and records Allah's command to establish prayer for His remembrance (Qur'an 20:14).

Salah structures the day around worship. It gives Muslims regular opportunities to remember Allah, express gratitude, seek guidance and forgiveness, and practise humility and discipline. The Qur'an says that prayer restrains immorality and wrongdoing (Qur'an 29:45).

The five prayers were established during the Night Journey and Ascension. The well-known narration describes the initial prescription of fifty prayers being reduced to five, while retaining the reward of fifty (Sahih al-Bukhari 349; Sahih Muslim 162a).

In summary, the primary reason is obedience to Allah and worship of Him. Remembrance, gratitude, spiritual discipline, and closeness to Allah are among the wisdoms and benefits of regular salah.""",
        "reference": "Qur'an 4:103; Qur'an 20:14; Qur'an 29:45; Sahih al-Bukhari 349; Sahih Muslim 162a",
    },
    "fasting": {
        "content": "Fasting in Ramadan is an act of worship that develops taqwa, patience, gratitude, and self-restraint.",
        "type": "knowledge",
        "detailed": """WHAT IS THE PURPOSE OF FASTING IN RAMADAN?

The central purpose of fasting is to develop taqwa—God-consciousness and mindfulness of Allah. The Qur'an explains that fasting is prescribed for believers so that they may become mindful of Allah (Qur'an 2:183).

During Ramadan, adult Muslims who are able are required to abstain from food, drink, and marital relations from dawn until sunset. The Qur'an identifies Ramadan as the month in which the Qur'an was revealed and describes the concession for illness or travel (Qur'an 2:184–185).

Fasting is not only going without food and drink. It trains self-restraint, patience, sincerity, and awareness of one's dependence on Allah. It can deepen gratitude for everyday provisions and compassion for people experiencing hardship. Muslims are also encouraged to increase prayer, Qur'an recitation, charity, and good conduct.

A hadith in Sahih al-Bukhari explains that whoever fasts Ramadan with faith and seeking reward will have previous sins forgiven (Sahih al-Bukhari 38). This is a promise connected with faith and seeking Allah's reward, not a claim that fasting removes the need for repentance or fulfilling other duties.

In short, Ramadan fasting is worship and obedience to Allah, with taqwa as its stated Qur'anic purpose and patience, self-discipline, gratitude, and compassion among its lessons.""",
        "reference": "Qur'an 2:183–185; Sahih al-Bukhari 38",
    },
}


def refresh_core_knowledge():
    """Upsert curated core entries without touching unrelated knowledge rows."""
    database.init_db()\n    conn = database.get_connection(database.DB_PATH)
    try:
        cursor = conn.cursor()
        for topic, item in CORE_KNOWLEDGE.items():
            cursor.execute("SELECT id FROM knowledge WHERE topic=?", (topic,))
            existing = cursor.fetchone()
            if existing:
                cursor.execute(
                    """UPDATE knowledge
                       SET content=?, type=?, detailed_content=?, reference=?
                       WHERE topic=?""",
                    (item["content"], item["type"], item["detailed"],
                     item["reference"], topic),
                )
            else:
                cursor.execute(
                    """INSERT INTO knowledge
                       (topic, content, type, detailed_content, reference)
                       VALUES (?, ?, ?, ?, ?)""",
                    (topic, item["content"], item["type"], item["detailed"],
                     item["reference"]),
                )
        conn.commit()
    finally:
        conn.close()
