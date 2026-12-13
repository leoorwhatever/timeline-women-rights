import sqlite3
import sys
import time
import requests
from prompt import PROMPT, SCHEMA
import json
from rules import is_suitable

# Название модели берём из команды запуска
MODEL = sys.argv[1]


conn = sqlite3.connect("events.db")
# Одни и те же 10 новостей для всех моделей, чтобы сравнение было честным
rows = conn.execute(
    "SELECT title, summary FROM news WHERE source = 'lenta_archive' "
    "ORDER BY id DESC LIMIT 10"
).fetchall()

print("МОДЕЛЬ:", MODEL)
total_time = 0
for title, summary in rows:
    text = title + ". " + summary[:600]
    start = time.time()
    resp = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": MODEL,
            "prompt": PROMPT.format(text=text),
            "stream": False,
            "format": SCHEMA,
            "options": {"temperature": 0, "num_predict": 200, "num_ctx": 2048},
        },
        timeout=900,
    )
    elapsed = time.time() - start
    total_time += elapsed
    print("-" * 60)
    print("НОВОСТЬ:", title)
    answer = resp.json()["response"]
    print("ОТВЕТ:", answer)
    try:
        decision = is_suitable(json.loads(answer))
        print("РЕШЕНИЕ:", "ПОДХОДИТ" if decision else "не подходит")
    except Exception:
        print("РЕШЕНИЕ: ответ не удалось разобрать")
    print(f"время: {elapsed:.1f} сек")

print("=" * 60)
print(f"МОДЕЛЬ {MODEL}: среднее время на новость {total_time / len(rows):.1f} сек")