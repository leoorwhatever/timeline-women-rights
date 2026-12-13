import re
import sqlite3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()
MODEL = "qwen2.5:7b"


@app.get("/api/events")
def get_events():
    conn = sqlite3.connect("events.db")
    rows = conn.execute(
        """
        SELECT n.id, n.title, n.published, n.link, e.category_final,
               e.country, e.summary
        FROM events e
        JOIN news n ON n.id = e.news_id
        JOIN review r ON r.news_id = n.id
        WHERE e.model = ? AND r.label = 1
        ORDER BY n.published
        """,
        (MODEL,),
    ).fetchall()
    conn.close()

    result = []
    for news_id, title, published, link, category, country, summary in rows:
        # берём только записи с датой вида 2019-12-14
        if not re.match(r"^\d{4}-\d{2}-\d{2}", published or ""):
            continue
        result.append({
            "id": news_id,
            "title": title,
            "date": published[:10],
            "link": link,
            "category": category,
            "country": country,
            "summary": summary,
        })
    return result


# страница сайта лежит в папке static
app.mount("/", StaticFiles(directory="static", html=True), name="static")