import json
import sqlite3
import sys
import time
import requests

from prompt import PROMPT, SCHEMA
from rules import is_suitable

MODEL = sys.argv[1]
LIMIT = int(sys.argv[2])

conn = sqlite3.connect("events.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS events (
    news_id INTEGER,
    model TEXT,
    country TEXT,
    victim_detail TEXT,
    victim TEXT,
    event_type TEXT,
    category TEXT,
    summary TEXT,
    suitable INTEGER,
    PRIMARY KEY (news_id, model)
)
""")

if len(sys.argv) > 3:
    # режим сравнения: берём те же новости, что уже обработала другая модель
    ref = sys.argv[3]
    rows = conn.execute(
        "SELECT id, title, summary FROM news "
        "WHERE id IN (SELECT news_id FROM events WHERE model = ?) "
        "AND id NOT IN (SELECT news_id FROM events WHERE model = ?) LIMIT ?",
        (ref, MODEL, LIMIT),
    ).fetchall()
else:
    rows = conn.execute(
        "SELECT id, title, summary FROM news "
        "WHERE id NOT IN (SELECT news_id FROM events WHERE model = ?) "
        "ORDER BY RANDOM() LIMIT ?",
        (MODEL, LIMIT),
    ).fetchall()

print(f"Модель {MODEL}, новостей к обработке: {len(rows)}")
start_all = time.time()
done = 0

for news_id, title, summary in rows:
    text = title + ". " + summary[:600]
    try:
        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODEL,
                "prompt": PROMPT.format(text=text),
                "stream": False,
                "format": SCHEMA,
                "options": {"temperature": 0, "num_predict": 300, "num_ctx": 2048},
            },
            timeout=600,
        )
        data = json.loads(resp.json()["response"])
        suitable = 1 if is_suitable(data, title) else 0
        conn.execute(
            "INSERT OR REPLACE INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (news_id, MODEL, data.get("country"), data.get("victim_detail"),
             data.get("victim"), data.get("event_type"), data.get("category"),
             data.get("summary"), suitable),
        )
        conn.commit()
    except Exception as e:
        print("Ошибка на новости", news_id, ":", e)
        continue

    done += 1
    if done % 10 == 0:
        per_item = (time.time() - start_all) / done
        left_min = per_item * (len(rows) - done) / 60
        print(f"  обработано {done} из {len(rows)}, осталось примерно {left_min:.0f} мин")

print("Готово.")