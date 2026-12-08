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
        "content": "Fasting in Ramadan is an act of worship whose stated Qur'anic purpose is to develop taqwa, or God-consciousness.",
        "type": "knowledge",
        "detailed": """WHAT IS THE PURPOSE OF FASTING IN RAMADAN?

The central purpose stated in the Qur'an is to develop taqwa—God-consciousness and mindfulness of Allah. Qur'an 2:183 explains that fasting is prescribed for believers so that they may become mindful of Allah.

Qur'an 2:184–185 explains the days of fasting, concessions for illness or travel, and that Ramadan is the month in which the Qur'an was revealed. Muslims who are able fast from dawn until sunset, abstaining from food, drink, and marital relations.

Fasting is more than hunger or thirst. It is worship and obedience to Allah, and it trains self-restraint, patience, sincerity, and awareness of one's dependence on Him. It can also deepen gratitude for everyday provisions and compassion for people facing hardship. Muslims are encouraged to increase prayer, Qur'an recitation, charity, and good conduct during Ramadan.

A report in Sahih al-Bukhari 38 states that whoever fasts Ramadan with faith and seeking reward will have previous sins forgiven. This is connected with faith and seeking Allah's reward; it does not remove the duties of repentance or other obligations.

In short, taqwa is the stated Qur'anic purpose, while patience, self-discipline, gratitude, and compassion are among the lessons of Ramadan.""",
        "reference": "Qur'an 2:183; Qur'an 2:184–185; Sahih al-Bukhari 38",
    },
    "charity": {
        "content": "Charity is important in Islam because it expresses worship, generosity, care for people in need, and obedience to Allah.",
        "type": "knowledge",
        "detailed": """WHY IS CHARITY IMPORTANT IN ISLAM?

Charity (including zakat and voluntary sadaqah) is an act of worship and a practical expression of faith. It helps people facing poverty and hardship, strengthens care within the community, and teaches generosity rather than attachment to wealth.

The Qur'an compares sincere spending in Allah's cause to a seed that grows many times over, illustrating the multiplied reward Allah may grant (Qur'an 2:261). It teaches believers to give from good things they have earned, not from inferior things they would not wish to receive themselves (Qur'an 2:267).

The Qur'an identifies people and causes eligible for zakat, including the poor, the needy, debtors, and stranded travellers (Qur'an 9:60). It also praises giving food to the needy, orphans, and captives (Qur'an 76:8).

Charity should be sincere and given respectfully. Qur'an 2:271 discusses giving openly or privately and says that concealing charity and giving it to the poor is better, while Allah is aware of what people do.

In short, charity matters because it fulfils a duty where applicable, supports vulnerable people, purifies a person's attitude toward wealth, and earns reward from Allah. The exact rulings for obligatory zakat depend on the relevant conditions and should not be confused with every voluntary act of charity.""",
        "reference": "Qur'an 2:261; Qur'an 2:267; Qur'an 2:271; Qur'an 9:60; Qur'an 76:8",
    },
}


def refresh_core_knowledge():
    """Upsert curated core entries without touching unrelated knowledge rows."""
    database.init_db()
    conn = database.get_connection(database.DB_PATH)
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
