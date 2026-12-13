import sqlite3
import sys

model = sys.argv[1] if len(sys.argv) > 1 else "qwen2.5:7b"
conn = sqlite3.connect("events.db")
print("Модель:", model)
print("Обработано:", conn.execute(
    "SELECT COUNT(*) FROM events WHERE model = ?", (model,)).fetchone()[0])
print("Подходящих:", conn.execute(
    "SELECT COUNT(*) FROM events WHERE model = ? AND suitable = 1", (model,)).fetchone()[0])
print()
print("Подходящие по категориям:")
for cat, cnt in conn.execute(
    "SELECT category_final, COUNT(*) FROM events "
    "WHERE model = ? AND suitable = 1 GROUP BY category_final ORDER BY 2 DESC",
    (model,),
):
    print(f"  {cat}: {cnt}")