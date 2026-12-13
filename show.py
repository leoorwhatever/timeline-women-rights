import sqlite3

conn = sqlite3.connect("events.db")
for title, link in conn.execute("SELECT title, link FROM news"):
    print(title)
    print(link)
    print()