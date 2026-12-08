import os
from database import DB_PATH, get_connection, hash_password


def seed_data():
    """Insert starter knowledge and optionally bootstrap an admin account.

    Existing admin credentials are never overwritten during application startup.
    The curated prayer entry is refreshed so older short seed rows cannot keep
    production retrieval below its minimum evidence threshold.
    """
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()

        data = [
            ("prayer", "🕌 Muslims are commanded to establish prayer at appointed times.", "knowledge",
             """🕌 WHY DO MUSLIMS PRAY FIVE TIMES A DAY?

The five daily salah are an obligation taught by Allah and His Messenger ﷺ. The Qur'an says that prayer is prescribed for believers at appointed times (Qur'an 4:103), and commands: “Establish prayer for My remembrance” (Qur'an 20:14).

Salah gives the day a regular rhythm of worship and remembrance. Muslims pause their daily activities to express gratitude, seek Allah's guidance and forgiveness, renew their relationship with Him, and practise humility and discipline. The Qur'an also says that prayer helps restrain immorality and wrongdoing (Qur'an 29:45).

The five daily prayers were prescribed during the Night Journey and Ascension. The well-known narration describes the original prescription of fifty prayers being reduced to five, while retaining the reward of fifty (Sahih al-Bukhari 349; Sahih Muslim 162a).

The Prophet ﷺ also compared the five daily prayers to bathing in a river five times a day, illustrating how regular prayer cleanses a person from sins (Sahih al-Bukhari 528; Sahih Muslim 667).

In short: Muslims pray five times because Allah commanded it, and because regular salah nurtures remembrance, gratitude, spiritual discipline, and closeness to Allah. These are explanations of its wisdom; the primary reason remains obedience and worship of Allah.
""",
             "Qur'an 4:103; Qur'an 20:14; Qur'an 29:45; Sahih al-Bukhari 349, 528; Sahih Muslim 162a, 667"),
            ("zakat", "💰 Zakat is 2.5% of yearly savings given to the needy.", "knowledge"),
            ("fasting", "🌙 Fasting in Ramadan teaches patience and self-control.", "knowledge"),
            ("hajj", "🕋 Hajj is pilgrimage to Makkah, required once if financially able.", "knowledge"),
            ("quran", "📖 Quran is the holy book revealed to Prophet Muhammad ﷺ.", "knowledge"),
            ("prophet", "🌟 Prophet Muhammad ﷺ is the final messenger of Islam.", "knowledge"),
            ("iman", "✨ Iman means faith in Allah, angels, books, messengers, day of judgment, destiny.", "knowledge"),
            ("islam", "☪ Islam means submission to the will of Allah.", "knowledge"),
            ("ihsan", "🌸 Ihsan means worship Allah as if you see Him.", "knowledge"),
            ("ramadan", "🌙 Ramadan is the 9th month of Islamic calendar.", "knowledge"),
            ("eid", "🎉 Eid is a festival celebrated after Ramadan and Hajj.", "knowledge"),
            ("charity", "🤝 Charity increases blessings and removes sins.", "knowledge"),
            ("dua", "🙏 Dua is supplication made to Allah.", "knowledge"),
            ("tawheed", "🕊 Tawheed means belief in oneness of Allah.", "knowledge"),
            ("angels", "👼 Angels are created from light.", "knowledge"),
            ("jannah", "🌿 Jannah is paradise promised to believers.", "knowledge"),
            ("jahannam", "🔥 Jahannam is hellfire.", "knowledge"),
            ("wudu", "💧 Wudu is purification before prayer.", "knowledge"),
            ("ghusl", "🚿 Ghusl is full body purification.", "knowledge"),
            ("adhan", "📢 Adhan is call to prayer.", "knowledge"),
            ("sunnah", "📜 Sunnah are teachings of Prophet ﷺ.", "knowledge"),
            ("hadith", "📚 Hadith are sayings of Prophet Muhammad ﷺ.", "knowledge"),
            ("umrah", "🕋 Umrah is minor pilgrimage.", "knowledge"),
            ("sawm", "🌙 Sawm means fasting.", "knowledge"),
            ("salah", "🕌 Salah means prayer.", "knowledge"),
            ("shahada", "☝ Shahada is declaration of faith.", "knowledge"),
            ("hijab", "🧕 Hijab is modest dress in Islam.", "knowledge"),
            ("halal", "✅ Halal means permissible.", "knowledge"),
            ("haram", "❌ Haram means forbidden.", "knowledge"),
            ("qiyamah", "⏳ Qiyamah is the Day of Judgment.", "knowledge"),
            ("music", "🎵 Some scholars consider music haram, others allow soft nasheeds without instruments. Avoid anything that leads to sin.", "guidance"),
            ("stress", "🧠 When stressed, remember Allah, pray 2 rakah, and make dua. Allah says 'Verily in remembrance of Allah do hearts find rest.'", "guidance"),
            ("depression", "💙 Islam encourages seeking help and making dua.", "guidance",
             """💙 FEELING DEPRESSED IN ISLAM

Islam acknowledges emotional pain.

📖 Quran (94:5-6):
"Indeed, with hardship comes ease."

Even Prophet Muhammad ﷺ faced sadness (Year of Sorrow).

✨ Practical Steps:
• Pray 2 rakah
• Make dua
• Talk to someone trusted
• Seek professional help if needed

🤲 Allah tests those He loves. Your pain is not ignored.
"""),
            ("travel prayer", "✈️ While travelling, you can shorten 4 rakah prayers to 2 rakah (Qasr).", "guidance"),
            ("forgiveness", "🤲 Allah is Most Forgiving. Sincerely repent and avoid repeating the sin.", "guidance"),
            ("patience", "⏳ Allah loves those who are patient (Sabr). Hardships remove sins.", "guidance"),
            ("gratitude", "🌼 If you are grateful, Allah will increase you (Quran 14:7).", "guidance"),
            ("halal income", "💼 Earning halal sustains blessings in life. Avoid interest (riba) and fraud.", "guidance"),
            ("parents", "👨‍👩‍👧 Islam commands kindness to parents after worship of Allah.", "guidance"),
            ("trust", "🤲 Tawakkul means placing reliance upon Allah while taking responsible, permissible means.", "guidance",
             """🤲 TAWAKKUL (RELIANCE UPON ALLAH)

Tawakkul is sincere reliance on Allah while making responsible efforts; it is not passive inaction.

Qur'an 3:159: After making a decision, put your trust in Allah. This is an editorial paraphrase; consult the Arabic text and translations.
Source: https://quran.com/3/159

Qur'an 65:3: Whoever places trust in Allah, Allah is sufficient for them. This is an editorial paraphrase; consult the Arabic text and translations.
Source: https://quran.com/65/3

Jami' at-Tirmidhi 2517: The report describes the instruction, "Tie it and rely upon Allah." Sunnah.com lists the Darussalam grading as Hasan; Imam al-Tirmidhi also describes the report as gharīb from Anas.
Source: https://sunnah.com/tirmidhi:2517

PRACTICAL MEANING:
• Make a thoughtful plan and take lawful, reasonable steps.
• Ask Allah for help and make du'a.
• After doing your part, entrust the outcome to Allah.
• If the outcome differs from your hopes, respond with patience and continue responsibly.

These summaries are paraphrases, not verbatim translations.
"""),
            ("anger", "🔥 Control anger. Prophet ﷺ said: The strong person is the one who controls himself when angry.", "guidance"),
        ]

        for item in data:
            topic, content, type_ = item[:3]
            detailed = item[3] if len(item) >= 4 else None
            reference = item[4] if len(item) >= 5 else None
            cursor.execute("SELECT id FROM knowledge WHERE topic=?", (topic,))
            existing = cursor.fetchone()

            if topic == "prayer":
                if existing:
                    cursor.execute(
                        """UPDATE knowledge
                           SET content=?, type=?, detailed_content=?, reference=?
                           WHERE topic=?""",
                        (content, type_, detailed, reference, topic),
                    )
                else:
                    cursor.execute(
                        """INSERT INTO knowledge
                           (topic, content, type, detailed_content, reference)
                           VALUES (?, ?, ?, ?, ?)""",
                        (topic, content, type_, detailed, reference),
                    )
            elif not existing:
                cursor.execute(
                    """INSERT INTO knowledge
                       (topic, content, type, detailed_content, reference)
                       VALUES (?, ?, ?, ?, ?)""",
                    (topic, content, type_, detailed, reference),
                )

        # Never reset or replace credentials for an existing account at startup.
        admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
        admin_username = os.getenv("ADMIN_USERNAME", "").strip()
        admin_password = os.getenv("ADMIN_PASSWORD", "")

        if admin_email and admin_username and admin_password:
            cursor.execute("SELECT id FROM users WHERE email=?", (admin_email,))
            if not cursor.fetchone():
                cursor.execute(
                    """INSERT INTO users (username, email, password, role)
                       VALUES (?, ?, ?, ?)""",
                    (admin_username, admin_email, hash_password(admin_password), "admin"),
                )

        conn.commit()
    finally:
        conn.close()
