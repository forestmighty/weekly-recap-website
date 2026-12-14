import json, datetime, urllib.request

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "weekly-recap/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

def epic(data=None):
    url = "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions?locale=en-US&country=US&allowCountries=US"
    data = data or get(url)
    out = []
    for g in data["data"]["Catalog"]["searchStore"]["elements"]:
        promo = g.get("promotions") or {}
        for kind, status in (("promotionalOffers", "Free now"), ("upcomingPromotionalOffers", "Coming soon")):
            for block in promo.get(kind) or []:
                for o in block.get("promotionalOffers", []):
                    if o.get("discountSetting", {}).get("discountPercentage") != 0:
                        continue
                    slug = None
                    for m in (g.get("offerMappings") or []) + ((g.get("catalogNs") or {}).get("mappings") or []):
                        if m.get("pageSlug"):
                            slug = m["pageSlug"]; break
                    slug = slug or g.get("productSlug") or g.get("urlSlug")
                    img = next((i["url"] for i in g.get("keyImages", []) if i.get("type") in ("OfferImageWide", "Thumbnail")), "")
                    price = ((g.get("price") or {}).get("totalPrice") or {}).get("fmtPrice", {}).get("originalPrice", "")
                    out.append({"id": "epic-" + g["id"], "platform": "Epic", "title": g["title"], "status": status,
                                "worth": price, "image": img, "start": o["startDate"], "end": o["endDate"],
                                "link": "https://store.epicgames.com/en-US/p/" + slug if slug else "https://store.epicgames.com/en-US/free-games"})
    return out

def steam():
    out = []
    for g in get("https://www.gamerpower.com/api/giveaways?platform=steam&type=game"):
        if g.get("status") != "Active":
            continue
        end = g.get("end_date") or ""
        out.append({"id": "steam-%s" % g["id"], "platform": "Steam", "title": g["title"].replace(" (Steam)", ""),
                    "status": "Free now", "worth": g.get("worth", ""), "image": g.get("image") or g.get("thumbnail", ""),
                    "start": g.get("published_date", ""), "end": end.replace(" ", "T") + "Z" if end and end != "N/A" else "",
                    "link": g.get("open_giveaway_url") or g.get("gamerpower_url", "")})
    return out

if __name__ == "__main__":
    games = []
    for fn in (epic, steam):
        try:
            games += fn()
        except Exception as e:
            print("skip", fn.__name__, e)
    if games:
        json.dump({"updated": datetime.datetime.utcnow().isoformat() + "Z", "games": games},
                  open("games.json", "w"), indent=1, ensure_ascii=False)
