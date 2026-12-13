import msvcrt
import sqlite3
import sys

MODEL = "qwen2.5:7b"
mode = sys.argv[1] if len(sys.argv) > 1 else "suitable"

conn = sqlite3.connect("events.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS review (
    news_id INTEGER PRIMARY KEY,
    label INTEGER
)
""")

if mode == "suitable":
    # проверяем то, что модель сочла подходящим (оценка точности)
    where = "e.suitable = 1"
else:
    # случайные новости из всех (оценка полноты)
    where = "1 = 1"

rows = conn.execute(
    "SELECT n.id, n.title, n.summary, n.link, n.published, "
    "e.category_final, e.country, e.summary, e.suitable "
    "FROM events e JOIN news n ON n.id = e.news_id "
    f"WHERE e.model = ? AND {where} "
    "AND n.id NOT IN (SELECT news_id FROM review) "
    "ORDER BY RANDOM()",
    (MODEL,),
).fetchall()

done = conn.execute("SELECT COUNT(*) FROM review").fetchone()[0]
print(f"Уже размечено: {done}. Осталось в этом режиме: {len(rows)}")
print("Клавиши: д = подходит, н = не подходит, п = пропустить, q = выйти")
print("Подходит = конкретная женщина или девочка пострадала от насилия/нарушения прав,")
print("или это закон/исследование про права и здоровье женщин (Россия и ближние страны).")

for news_id, title, text, link, date, cat, country, llm_summary, suitable in rows:
    print()
    print("=" * 70)
    print(date, "|", country, "|", cat)
    print("ЗАГОЛОВОК:", title)
    print("ТЕКСТ:", text[:400].replace("\n", " "))
    print("Решение модели:", "ПОДХОДИТ" if suitable else "не подходит")
    print("Ваш ответ (д/н/п/q)? ", end="", flush=True)
    while True:
        key = msvcrt.getwch().lower()
        if key in ("д", "y"):
            conn.execute("INSERT OR REPLACE INTO review VALUES (?, 1)", (news_id,))
            break
        if key in ("н", "n"):
            conn.execute("INSERT OR REPLACE INTO review VALUES (?, 0)", (news_id,))
            break
        if key in ("п", "s"):
            break
        if key == "q":
            conn.commit()
            print("\nСохранено. Выход.")
            sys.exit()
    conn.commit()
    print(key)

print("Все новости размечены.")