import sqlite3
import sys

model = sys.argv[1]
conn = sqlite3.connect("events.db")
query = """
SELECT n.title, e.category, e.country, e.victim, e.victim_detail,
       e.event_type, e.suitable
FROM events e JOIN news n ON n.id = e.news_id
WHERE e.model = ?
ORDER BY e.suitable DESC
"""
for title, category, country, victim, detail, etype, suitable in conn.execute(query, (model,)):
    mark = "ПОДХОДИТ    " if suitable else "не подходит "
    print(mark, "|", category, "|", country, "|", etype)
    print("   ", title)
    print("    пострадавший:", victim, "(", detail, ")")
    print()