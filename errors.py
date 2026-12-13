import sqlite3

conn = sqlite3.connect("events.db")
query = """
SELECT n.title, e.category_final, e.country, e.summary
FROM review r
JOIN news n ON n.id = r.news_id
JOIN events e ON e.news_id = n.id AND e.model = 'qwen2.5:7b'
WHERE r.label = 0 AND e.suitable = 1
"""
for title, cat, country, summary in conn.execute(query):
    print(cat, "|", country)
    print("   ", title)
    print("   ", summary)
    print()