import sqlite3
from rules import is_suitable, refine_category

conn = sqlite3.connect("events.db")
try:
    conn.execute("ALTER TABLE events ADD COLUMN category_final TEXT")
except sqlite3.OperationalError:
    pass  # колонка уже есть

rows = conn.execute(
    "SELECT e.news_id, e.model, e.country, e.victim_detail, e.victim, "
    "e.event_type, e.category, e.summary, n.title, n.summary "
    "FROM events e JOIN news n ON n.id = e.news_id"
).fetchall()

changed = 0
for news_id, model, country, detail, victim, etype, cat, summ, title, original in rows:
    data = {"country": country, "victim_detail": detail, "victim": victim,
            "event_type": etype, "category": cat, "summary": summ}
    new = 1 if is_suitable(data, title) else 0
    final = refine_category(cat, title, (summ or "") + " " + (original or "")[:600])
    cur = conn.execute(
        "UPDATE events SET suitable = ?, category_final = ? "
        "WHERE news_id = ? AND model = ?",
        (new, final, news_id, model),
    )
    changed += cur.rowcount

conn.commit()
print("Пересчитано записей:", len(rows))