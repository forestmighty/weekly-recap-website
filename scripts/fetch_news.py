import json, re, urllib.request, datetime
import xml.etree.ElementTree as ET
FEEDS = {
 "news": [("BBC World","https://feeds.bbci.co.uk/news/world/rss.xml"),
          ("NPR","https://feeds.npr.org/1001/rss.xml"),
          ("BBC Business","https://feeds.bbci.co.uk/news/business/rss.xml")],
 "science": [("Phys.org","https://phys.org/rss-feed/"),
             ("BBC Science","https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"),
             ("BBC Tech","https://feeds.bbci.co.uk/news/technology/rss.xml")],
}
def clean(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    t = re.sub(r"\s+", " ", t).strip()
    return t[:220] + ("..." if len(t) > 220 else "")
def read(url):
    req = urllib.request.Request(url, headers={"User-Agent": "weekly-recap/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return ET.fromstring(r.read())
out = {"updated": datetime.datetime.utcnow().isoformat() + "Z"}
for key, feeds in FEEDS.items():
    items = []
    for name, url in feeds:
        count = 0
        try:
            for it in read(url).iter("item"):
                items.append({"source": name, "title": clean(it.findtext("title")),
                              "summary": clean(it.findtext("description")),
                              "link": (it.findtext("link") or "").strip()})
                count += 1
                if count >= 2:
                    break
        except Exception as e:
            print("skip", name, e)
    out[key] = items[:6]
if out.get("news") or out.get("science"):
    json.dump(out, open("news.json", "w"), indent=1, ensure_ascii=False)
