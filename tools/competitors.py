#!/usr/bin/env python3
"""Concurrenten volgen via de officiële Business Discovery-API (alleen openbare cijfers van zakelijke/creator-accounts).

Leest data/competitors_list.json, schrijft data/competitors.json:
- per account: volgers en de laatste 25 posts (caption, likes, reacties, type, datum, link)
- 'top_recent': posts van de afgelopen 14 dagen die ≥ 2× beter scoren dan gebruikelijk voor dat account
Engagement = (likes + reacties) ÷ volgers. Deelacties/bereik van anderen zijn niet openbaar.
"""
import datetime as dt, os, statistics
from common import IGError, ig, ig_user, load, now, save

TOKEN = os.environ.get("IG_TOKEN", "")
FIELDS = ("business_discovery.username({u}){{username,name,followers_count,media_count,"
          "media.limit(25){{id,caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink}}}}")


def main():
    lst = load("data/competitors_list.json", {"accounts": []})
    t = now()
    out = {"updated": t.isoformat(timespec="seconds"), "accounts": {}, "top_recent": []}
    uid = ig_user(TOKEN)
    for name in lst.get("accounts", []):
        try:
            bd = ig("GET", uid, TOKEN, fields=FIELDS.format(u=name))["business_discovery"]
        except (IGError, KeyError) as e:
            out["accounts"][name] = {"ok": False, "error": str(e)[:200]}
            print("niet gelukt:", name, e)
            continue
        fol = bd.get("followers_count") or 0
        posts = []
        for m in (bd.get("media") or {}).get("data", []):
            likes, com = m.get("like_count"), m.get("comments_count") or 0
            eng = ((likes or 0) + com) / fol if fol else None
            posts.append({"caption": (m.get("caption") or "")[:400], "likes": likes, "comments": com,
                          "type": m.get("media_product_type") or m.get("media_type"),
                          "timestamp": m.get("timestamp"), "permalink": m.get("permalink"),
                          "engagement": round(eng, 5) if eng is not None else None})
        engs = [p["engagement"] for p in posts if p["engagement"] is not None and p["likes"] is not None]
        med = statistics.median(engs) if engs else None
        for p in posts:
            p["x_gemiddeld"] = round(p["engagement"] / med, 2) if med and p["engagement"] is not None and p["likes"] is not None else None
        out["accounts"][name] = {"ok": True, "followers": fol, "media_count": bd.get("media_count"),
                                 "median_engagement": med, "posts": posts}
        cutoff = t - dt.timedelta(days=14)
        for p in posts:
            ts = p["timestamp"] and dt.datetime.fromisoformat(p["timestamp"].replace("+0000", "+00:00"))
            if ts and ts >= cutoff and (p["x_gemiddeld"] or 0) >= 2:
                out["top_recent"].append(dict(p, account=name))
        print(f"{name}: {fol} volgers, {len(posts)} posts")
    out["top_recent"].sort(key=lambda p: -(p["x_gemiddeld"] or 0))
    out["top_recent"] = out["top_recent"][:15]
    save("data/competitors.json", out)


if __name__ == "__main__":
    main()
