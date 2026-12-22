import urllib.request
import xml.etree.ElementTree as ET
import json
import re
import html
from datetime import datetime, timezone
from pathlib import Path

RSS_URL = "https://tokamachisogo-hs.note.jp/rss"

req = urllib.request.Request(
    RSS_URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    xml_data = response.read()

root = ET.fromstring(xml_data)

def get_text(element, name):
    for child in element:
        if child.tag.split("}")[-1] == name:
            return child.text or ""
    return ""

items = []

for entry in root.iter():
    if entry.tag.split("}")[-1] not in ("item", "entry"):
        continue

    title = get_text(entry, "title")
    link = get_text(entry, "link")

    if not link:
        for child in entry:
            if child.tag.split("}")[-1] == "link":
                link = child.attrib.get("href", "")
                break

    date = (
        get_text(entry, "pubDate")
        or get_text(entry, "published")
        or get_text(entry, "updated")
    )

    if date:
        try:
            from email.utils import parsedate_to_datetime
            from datetime import datetime

            dt = parsedate_to_datetime(date)
            date = dt.strftime("%Y年%m月%d日")
        except (TypeError, ValueError):
            try:
                dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
                date = dt.strftime("%Y年%m月%d日")
            except ValueError:
                pass
    
    description = (
        get_text(entry, "encoded")
        or get_text(entry, "description")
        or get_text(entry, "summary")
    )

    image_match = re.search(
        r'<img[^>]+src=["\']([^"\']+)',
        description,
        re.IGNORECASE
    )
    image = html.unescape(image_match.group(1)) if image_match else ""

    if not image:
        image = get_text(entry, "thumbnail")

    items.append({
        "title": html.unescape(title),
        "date": date,
        "link": link,
        "image": image
    })

Path("data").mkdir(exist_ok=True)

with open("data/news.json", "w", encoding="utf-8") as f:
    json.dump(
        {"items": items[:5]},
        f,
        ensure_ascii=False,
        indent=2
    )

print("note記事を取得しました:", len(items))
