#!/usr/bin/env python3
"""Plaatst goedgekeurde posts waarvan het tijdstip is aangebroken (draait elke 10 min via GitHub Actions).

Regels:
- Alleen posts met data/decisions/<id>.approved.json en nog niet gepubliceerd.
- Maximaal één post per run, en minimaal `min_gap_minutes` tussen twee posts.
- Posts die meer dan `max_late_hours` te laat zijn goedgekeurd worden niet meer geplaatst
  (die krijgen een foutmelding zodat de dagelijkse AI-taak een vervanger maakt).
- Na 3 mislukte pogingen wordt het opgegeven en komt er een foutbestand in data/errors/.
"""
import datetime as dt, os, sys, time
from common import CONFIG, IGError, decision, ig, jitter, load, now, pages_url, published, save, scheduled, url_ok

TOKEN = os.environ.get("IG_TOKEN", "")
DRY = "--dry-run" in sys.argv


def wait_ready(cid, max_wait=600):
    t0 = time.time()
    while True:
        st = ig("GET", cid, TOKEN, fields="status_code,status").get("status_code")
        if st in ("FINISHED", "PUBLISHED"):
            return
        if st in ("ERROR", "EXPIRED"):
            raise IGError(f"container {cid} status {st}")
        if time.time() - t0 > max_wait:
            raise IGError(f"container {cid} niet klaar na {max_wait}s")
        time.sleep(15)


def create(uid, p, base):
    urls = [base + m for m in p["media"]]
    cap = p["caption"]
    if p["format"] == "post":
        cid = ig("POST", f"{uid}/media", TOKEN, image_url=urls[0], caption=cap)["id"]
    elif p["format"] == "carousel":
        kids = [ig("POST", f"{uid}/media", TOKEN, image_url=u, is_carousel_item="true")["id"] for u in urls]
        for k in kids:
            wait_ready(k, 120)
        cid = ig("POST", f"{uid}/media", TOKEN, media_type="CAROUSEL", children=",".join(kids), caption=cap)["id"]
    else:
        video = next(u for u in urls if u.endswith(".mp4"))
        cover = next((u for u in urls if u.endswith("cover.jpg")), None)
        extra = {"cover_url": cover} if cover else {}
        try:
            cid = ig("POST", f"{uid}/media", TOKEN, media_type="REELS", video_url=video, caption=cap,
                     share_to_feed="true", **extra)["id"]
        except IGError:
            cid = ig("POST", f"{uid}/media", TOKEN, media_type="REELS", video_url=video, caption=cap)["id"]
    wait_ready(cid)
    return cid


def main():
    q = load("data/queue.json", {"posts": []})
    t = now()
    gap = dt.timedelta(minutes=CONFIG.get("min_gap_minutes", 120))
    late = dt.timedelta(hours=CONFIG.get("max_late_hours", 12))

    pubs = [published(p["id"]) for p in q["posts"]]
    last = max((dt.datetime.fromisoformat(x["published_at"]) for x in pubs if x), default=None)

    due = [p for p in q["posts"] if decision(p["id"]) == "approved" and not published(p["id"])
           and scheduled(p) + dt.timedelta(minutes=jitter(p["id"])) <= t and p.get("media")]
    due.sort(key=scheduled)
    if not due:
        print("niets te plaatsen")
        return
    for p in due:
        errf = f"data/errors/{p['id']}.json"
        err = load(errf, {"attempts": 0})
        if err.get("gave_up"):
            continue
        if t - scheduled(p) > late:
            save(errf, dict(err, gave_up=True, message=f"Te laat goedgekeurd (meer dan {CONFIG.get('max_late_hours', 12)} uur na het geplande tijdstip); niet meer geplaatst.",
                            at=t.isoformat(timespec="seconds")))
            print("te laat:", p["id"])
            continue
        if last and t - last < gap:
            print(f"wacht: vorige post was {t - last} geleden")
            return
        offline = [m for m in p["media"] if not url_ok(pages_url() + m)]
        if offline:
            print("media nog niet online (GitHub Pages bouwt nog?), volgende run opnieuw:", offline[0])
            return
        print("plaatsen:", p["id"])
        if DRY:
            return
        try:
            me = ig("GET", "me", TOKEN, fields="user_id,username")
            uid = me.get("user_id") or me["id"]
            cid = create(uid, p, pages_url())
            mid = ig("POST", f"{uid}/media_publish", TOKEN, creation_id=cid)["id"]
            info = ig("GET", mid, TOKEN, fields="permalink,timestamp")
            save(f"data/published/{p['id']}.json", dict(media_id=mid, permalink=info.get("permalink"),
                                                         published_at=now().isoformat(timespec="seconds")))
            errpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", errf)
            if os.path.exists(errpath):
                os.remove(errpath)
            print("geplaatst:", mid, info.get("permalink"))
            authf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "errors", "_auth.json")
            if os.path.exists(authf):
                os.remove(authf)
        except IGError as e:
            if "OAuth" in str(e) or "access token" in str(e).lower():
                # koppelingsprobleem: post niet opgeven, wel melden
                save("data/errors/_auth.json", {"message": str(e), "at": now().isoformat(timespec="seconds")})
                print("koppelingsfout:", e)
                return
            err["attempts"] += 1
            err.update(message=str(e), at=now().isoformat(timespec="seconds"), gave_up=err["attempts"] >= 3)
            save(errf, err)
            print("fout:", e)
        return  # maximaal één post per run


if __name__ == "__main__":
    main()
