import sqlite3
import feedparser
import re

# Откуда берём новости
FEEDS = [
    "https://lenta.ru/rss/news",
    "https://tass.ru/rss/v2.xml",
    "https://www.kommersant.ru/RSS/news.xml",
]

# Слова про женщин и слова про насилие (берём только корни слов)
# Слова ищем только в НАЧАЛЕ слова (\b), чтобы не цеплять середину чужих слов
WOMEN_RE = re.compile(
    r"\b(женщин|девушк|девочк|жена\b|жену\b|жены\b|жене\b|женой\b|"
    r"супруг|школьниц|студентк|мать\b|матери\b|матерью\b|"
    r"бабушк|дочь\b|дочер|сестр|пенсионерк)"
)
VIOLENCE_RE = re.compile(
    r"\b(насили|изнасил|убий|убил|убит|избил|избит|побои|побоям|"
    r"домогат|похищ|пропал|пропав|зарезал|задушил|расправ|"
    r"расчленен|тело\b|тела\b|труп|харассмент)"
)

def is_relevant(text):
    text = text.lower()
    return bool(WOMEN_RE.search(text)) and bool(VIOLENCE_RE.search(text))

# Создаём базу и таблицу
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

added = 0
for url in FEEDS:
    feed = feedparser.parse(url)
    print(url, "-> новостей в ленте:", len(feed.entries))
    for item in feed.entries:
        title = item.get("title", "")
        summary = item.get("summary", "")
        if not is_relevant(title + " " + summary):
            continue
        cursor = conn.execute(
            "INSERT OR IGNORE INTO news (title, summary, link, published, source) "
            "VALUES (?, ?, ?, ?, ?)",
            (title, summary, item.get("link", ""), item.get("published", ""), url),
        )
        added += cursor.rowcount

conn.commit()
total = conn.execute("SELECT COUNT(*) FROM news").fetchone()[0]
print("Добавлено новых:", added)
print("Всего в базе:", total)
conn.close()