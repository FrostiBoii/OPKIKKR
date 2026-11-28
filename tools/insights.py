#!/usr/bin/env python3
"""Haalt statistieken op van gepubliceerde posts en van het account -> data/stats.json.

Per post wordt elke metric los opgevraagd: niet elke metric bestaat voor elk formaat,
en één onbekende metric zou anders de hele aanvraag laten mislukken.
"""
import datetime as dt, os
from common import IGError, ig, load, now, published, save

TOKEN = os.environ.get("IG_TOKEN", "")
METRICS = ["reach", "views", "likes", "comments", "shares", "saved", "total_interactions", "follows", "profile_visits"]
MAX_AGE_DAYS = 30


def main():
    q = load("data/queue.json", {"posts": []})
    stats = load("data/stats.json", {"posts": {}, "followers_history": []})
    t = now()
    me = ig("GET", "me", TOKEN, fields="user_id,username,followers_count,media_count")
    stats["account"] = {k: me.get(k) for k in ("username", "followers_count", "media_count")}
    today = t.date().isoformat()
    hist = [h for h in stats.get("followers_history", []) if h["date"] != today]
    hist.append({"date": today, "followers": me.get("followers_count")})
    stats["followers_history"] = hist[-365:]

    for p in q["posts"]:
        pub = published(p["id"])
        if not pub:
            continue
        age = t - dt.datetime.fromisoformat(pub["published_at"])
        old = stats["posts"].get(p["id"], {})
        if age > dt.timedelta(days=MAX_AGE_DAYS) and old:
            continue  # cijfers staan vast
        row = {"media_id": pub["media_id"], "permalink": pub.get("permalink"), "type": p["type"],
               "format": p["format"], "date": p["date"], "time": p["time"],
               "age_hours": round(age.total_seconds() / 3600, 1), "updated": t.isoformat(timespec="seconds")}
        for m in METRICS:
            try:
                r = ig("GET", f"{pub['media_id']}/insights", TOKEN, metric=m)
                row[m] = r["data"][0]["values"][0]["value"] if r.get("data") else None
            except (IGError, KeyError, IndexError):
                row[m] = old.get(m)
        stats["posts"][p["id"]] = row
    stats["updated"] = t.isoformat(timespec="seconds")
    save("data/stats.json", stats)
    print(f"statistieken bijgewerkt voor {len(stats['posts'])} posts, volgers: {me.get('followers_count')}")


if __name__ == "__main__":
    main()
