import os
import sqlite3

from database import DB_PATH, hash_password


def seed_data():
    """Seed starter knowledge without overwriting existing user/admin data."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()

        data = [
            ("prayer", "Salah is one of the Five Pillars of Islam.", "knowledge",
             """Salah (prayer) is one of the Five Pillars of Islam and a central act of worship.
Muslims perform five obligatory prayers each day: Fajr, Dhuhr, Asr, Maghrib and Isha.
Salah is an act of remembrance, gratitude, discipline and direct worship of Allah.
The Quran says that prayer restrains a person from shameful and unjust deeds (Quran 29:45).
The Prophet Muhammad ﷺ described prayer as the first deed a person will be accountable for.
Pray with sincerity, learn the meanings of the recitations, and observe the conditions of prayer.""",
             "Quran 29:45; Sahih al-Bukhari 527"),
            ("zakat", "Zakat is an obligatory form of charity for eligible Muslims.", "knowledge",
             """Zakat is an obligatory act of worship and one of the Five Pillars of Islam.
It purifies wealth and supports eligible people in need. It is due when a Muslim's qualifying
wealth reaches the applicable nisab and the required conditions are met. The commonly taught
rate for qualifying cash and savings is 2.5% after one lunar year, though different asset types
have their own rules. Zakat is distinct from voluntary sadaqah. For a personal calculation,
the asset type, debts, nisab and timing should be checked with a qualified scholar.""",
             "Quran 9:60; Quran 2:43"),
            ("fasting", "Fasting in Ramadan is an act of worship that develops taqwa, patience and self-control.", "knowledge",
             """Fasting (sawm) in Ramadan is an obligation for adult Muslims who are able to fast,
with recognized exemptions and make-up or compensation rules for particular circumstances.
From dawn until sunset, a fasting person abstains from food, drink and marital relations,
and also strives to avoid sinful speech and conduct. Fasting is prescribed so that believers
may develop taqwa (God-consciousness), as stated in Quran 2:183. It teaches patience,
self-discipline, gratitude and empathy for people experiencing hunger. Islam provides
concessions for illness, travel and other circumstances described in Islamic law.""",
             "Quran 2:183-185; Sahih al-Bukhari 1901"),
            ("hajj", "Hajj is pilgrimage to Makkah, required once if financially and physically able.", "knowledge"),
            ("quran", "Quran is the holy book revealed to Prophet Muhammad ﷺ.", "knowledge"),
            ("prophet", "Prophet Muhammad ﷺ is the final messenger of Islam.", "knowledge"),
            ("iman", "Iman means faith in Allah, angels, books, messengers, the Last Day and divine decree.", "knowledge"),
            ("islam", "Islam means submission to the will of Allah.", "knowledge"),
            ("ihsan", "Ihsan means worshipping Allah with sincere awareness of Him.", "knowledge"),
            ("ramadan", "Ramadan is the ninth month of the Islamic calendar.", "knowledge"),
            ("eid", "Eid is a festival celebrated by Muslims.", "knowledge"),
            ("charity", "Charity (sadaqah) is voluntary giving and helping others for the sake of Allah.", "knowledge",
             """Charity in Islam includes obligatory zakat and voluntary sadaqah.
It can include giving money or food, helping someone in need, offering useful assistance,
and other sincere acts of kindness. The Quran encourages believers to spend from what
Allah has provided and identifies categories of people eligible for zakat (Quran 9:60).
Charity should be given sincerely, without humiliating recipients or seeking praise.
Even a kind word and helpful action can be forms of charity. Zakat has specific eligibility
and calculation rules, while voluntary sadaqah is broader.""",
             "Quran 2:261; Quran 9:60; Sahih al-Bukhari 6021"),
            ("dua", "Dua is supplication made to Allah.", "knowledge"),
            ("tawheed", "Tawheed means belief in the oneness of Allah.", "knowledge"),
            ("angels", "Angels are created by Allah and obey His commands.", "knowledge"),
            ("jannah", "Jannah is the Paradise promised by Allah.", "knowledge"),
            ("jahannam", "Jahannam refers to Hell in Islamic belief.", "knowledge"),
            ("wudu", "Wudu is ritual purification before prayer.", "knowledge"),
            ("ghusl", "Ghusl is full-body ritual purification.", "knowledge"),
            ("adhan", "Adhan is the call to prayer.", "knowledge"),
            ("sunnah", "Sunnah refers to the teachings and example of Prophet Muhammad ﷺ.", "knowledge"),
            ("hadith", "Hadith are reports about the sayings, actions and approvals of Prophet Muhammad ﷺ.", "knowledge"),
            ("umrah", "Umrah is a pilgrimage to Makkah that can be performed outside the Hajj season.", "knowledge"),
            ("sawm", "Sawm means fasting.", "knowledge"),
            ("salah", "Salah means prayer.", "knowledge"),
            ("shahada", "Shahada is the declaration of faith.", "knowledge"),
            ("hijab", "Hijab refers to modesty and covering in Islam.", "knowledge"),
            ("halal", "Halal means permissible.", "knowledge"),
            ("haram", "Haram means prohibited.", "knowledge"),
            ("qiyamah", "Qiyamah is the Day of Judgment.", "knowledge"),
            ("music", "Scholarly views on music differ; specific rulings should be discussed with qualified scholars.", "guidance"),
            ("stress", "When stressed, Muslims may find comfort in prayer, remembrance of Allah, support and seeking appropriate help.", "guidance"),
            ("depression", "Islam encourages compassion, spiritual support and seeking appropriate professional help when needed.", "guidance"),
            ("travel prayer", "A traveller may have concessions such as shortening certain prayers, subject to Islamic legal conditions.", "guidance"),
            ("forgiveness", "Allah is Most Forgiving. Sincere repentance (tawbah) includes remorse, stopping the sin and resolving not to return to it.", "guidance",
             """A Muslim can seek Allah's forgiveness through sincere tawbah (repentance).
The commonly described conditions of repentance are: stop the sin, feel sincere remorse,
and make a firm intention not to return to it. If another person's rights were harmed,
make amends and return what is due where possible. Frequently say Astaghfirullah,
make dua, and follow a bad deed with good deeds. Do not despair of Allah's mercy.
For complex situations, ask a qualified and trusted scholar.""",
             "Quran 39:53; Quran 3:135; Sahih Muslim 2759"),
            ("patience", "Allah encourages patience (sabr) and perseverance.", "guidance"),
            ("gratitude", "The Quran teaches gratitude to Allah (Quran 14:7).", "guidance"),
            ("halal income", "Islam encourages lawful earning and prohibits fraud and exploitation.", "guidance"),
            ("parents", "Islam emphasizes kindness and good treatment toward parents.", "guidance"),
            ("anger", "Islam teaches controlling anger and responding with patience.", "guidance"),
        ]

        for item in data:
            topic, content, type_ = item[:3]
            detailed = item[3] if len(item) >= 4 else None
            reference = item[4] if len(item) >= 5 else None

            cursor.execute(
                "SELECT id, content, detailed_content, reference FROM knowledge WHERE topic=?",
                (topic,)
            )
            existing = cursor.fetchone()

            if not existing:
                cursor.execute(
                    """INSERT INTO knowledge
                       (topic, content, type, detailed_content, reference)
                       VALUES (?, ?, ?, ?, ?)""",
                    (topic, content, type_, detailed, reference),
                )
            elif detailed and not (existing[2] or "").strip():
                # Backfill only missing detail; do not overwrite existing curated records.
                cursor.execute(
                    """UPDATE knowledge
                       SET detailed_content=?, reference=COALESCE(NULLIF(reference, ''), ?)
                       WHERE id=?""",
                    (detailed, reference, existing[0]),
                )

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
