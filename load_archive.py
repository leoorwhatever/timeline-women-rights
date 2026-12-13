import os
import re
import sqlite3
import pandas as pd

FILES = [
    "lenta-ru-news.csv",
    "lenta_ru_news_2019_2023.csv",
    "lenta_ru_news_2024_2026.csv",
]

WOMEN_RE = re.compile(
    r"\b(женщин|девушк|девочк|жена\b|жену\b|жены\b|жене\b|женой\b|"
    r"супруг|школьниц|студентк|мать\b|матери\b|матерью\b|"
    r"бабушк|дочь\b|дочер|сестр|пенсионерк|"
    r"беременн|роженниц|работниц|сотрудниц|мам\b|матер)"
)
VIOLENCE_RE = re.compile(
    r"\b(насили|изнасил|убий|убил|убит|избил|избит|побои|побоям|"
    r"домогат|похищ|зарезал|задушил|расправ|расчленен|"
    r"аборт|репродуктив|принужден|принуди|дискриминац|уволи|увольн|"
    r"сексизм|суррогат|контрацеп|роддом|роды\b|родов|декрет|"
    r"декриминализац|домашн\w+ насил)"
)

def is_relevant(text):
    text = text.lower()
    return bool(WOMEN_RE.search(text)) and bool(VIOLENCE_RE.search(text))

conn = sqlite3.connect("events.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    summary TEXT,
    link TEXT UNIQUE,
    published TEXT,
    source TEXT
)
""")

for name in FILES:
    path = os.path.join("data", name)
    if not os.path.exists(path):
        print("Файл не найден, пропускаю:", name)
        continue
    print("=" * 60)
    print("Читаю:", name)
    found = 0
    processed = 0

    reader = pd.read_csv(
        path,
        usecols=["url", "title", "text", "topic", "date"],
        dtype=str,
        chunksize=20000,
        on_bad_lines="skip",
    )
    for chunk in reader:
        chunk = chunk.fillna("")
        processed += len(chunk)

        # единый формат даты: 1914/09/16 -> 1914-09-16
        chunk["date"] = chunk["date"].str.replace("/", "-", regex=False)

        # убираем исторический раздел и всё старше 1999 года
        chunk = chunk[chunk["topic"] != "Библиотека"]
        chunk = chunk[chunk["date"] >= "1999-01-01"]

        rows = []
        for url, title, text, date in zip(
            chunk["url"], chunk["title"], chunk["text"], chunk["date"]
        ):
            head = title + " " + text[:600]
            if is_relevant(head):
                rows.append((title, text[:2000], url, date, "lenta_archive"))

        conn.executemany(
            "INSERT OR IGNORE INTO news (title, summary, link, published, source) "
            "VALUES (?, ?, ?, ?, ?)",
            rows,
        )
        conn.commit()
        found += len(rows)
        print(f"  просмотрено {processed}, подошло {found}")

print("=" * 60)
total = conn.execute("SELECT COUNT(*) FROM news").fetchone()[0]
print("Всего в базе:", total)
print()
print("По годам:")
query = """
SELECT substr(published, 1, 4) AS year, COUNT(*)
FROM news WHERE source = 'lenta_archive'
GROUP BY year ORDER BY year
"""
for year, cnt in conn.execute(query):
    print(year, cnt)
conn.close()