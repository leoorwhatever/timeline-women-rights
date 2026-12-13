import feedparser

url = "https://lenta.ru/rss/news"
feed = feedparser.parse(url)

print("Найдено новостей:", len(feed.entries))
print()

for item in feed.entries[:5]:
    print(item.title)
    print(item.link)
    print()