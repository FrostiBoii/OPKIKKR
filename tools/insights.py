#!/usr/bin/env python3
"""Haalt statistieken op van gepubliceerde posts en van het account -> data/stats.json.

Per post wordt elke metric los opgevraagd: niet elke metric bestaat voor elk formaat,
en één onbekende metric zou anders de hele aanvraag laten mislukken.
"""
import datetime as dt, os
from common import IGError, ig, ig_user, load, now, published, save

TOKEN = os.environ.get("IG_TOKEN", "")
METRICS = ["reach", "views", "likes", "comments", "shares", "saved", "total_interactions", "follows", "profile_visits"]
REEL_METRICS = ["ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate"]  # kijktijd in ms, skip-rate in %
MAX_AGE_DAYS = 30


def main():
    q = load("data/queue.json", {"posts": []})
    stats = load("data/stats.json", {"posts": {}, "followers_history": []})
    t = now()
    try:
        me = ig("GET", ig_user(TOKEN), TOKEN, fields="username,followers_count,media_count")
    except IGError as e:
        stats["error"] = {"message": str(e), "at": t.isoformat(timespec="seconds")}
        save("data/stats.json", stats)
        print("statistieken ophalen mislukt:", e)
        return
    stats.pop("error", None)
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
               "format": p["format"], "date": (pub.get("slot") or f"{p.get('date')} {p.get('time')}")[:10],
               "time": (pub.get("slot") or f"{p.get('date')} {p.get('time')}")[11:16], "reserve": bool(p.get("reserve")),
               "age_hours": round(age.total_seconds() / 3600, 1), "updated": t.isoformat(timespec="seconds")}
        for m in METRICS + (REEL_METRICS if p["format"] == "reel" else []):
            try:
                r = ig("GET", f"{pub['media_id']}/insights", TOKEN, metric=m)
                row[m] = r["data"][0]["values"][0]["value"] if r.get("data") else None
            except (IGError, KeyError, IndexError):
                row[m] = old.get(m)
        stats["posts"][p["id"]] = row
    # uitschieters: post 3–72 uur oud met ≥ 2,5× het mediane bereik van de andere posts
    reaches = {k: v.get("reach") for k, v in stats["posts"].items() if v.get("reach")}
    alerted = set(stats.get("alerted", []))
    for k, v in stats["posts"].items():
        others = [r for kk, r in reaches.items() if kk != k]
        if k in alerted or not v.get("reach") or len(others) < 3 or not (3 <= (v.get("age_hours") or 0) <= 72):
            continue
        med = sorted(others)[len(others) // 2]
        if v["reach"] >= max(2.5 * med, 200):
            stats.setdefault("alerts", []).append({"id": k, "reach": v["reach"], "x_mediaan": round(v["reach"] / med, 1),
                                                   "shares": v.get("shares"), "permalink": v.get("permalink"),
                                                   "at": t.isoformat(timespec="seconds")})
            alerted.add(k)
    stats["alerted"] = sorted(alerted)
    stats["alerts"] = stats.get("alerts", [])[-20:]
    stats["updated"] = t.isoformat(timespec="seconds")
    save("data/stats.json", stats)
    print(f"statistieken bijgewerkt voor {len(stats['posts'])} posts, volgers: {me.get('followers_count')}")


if __name__ == "__main__":
    main()
