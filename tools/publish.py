#!/usr/bin/env python3
"""Plaatst posts op hun tijdslot (draait elke 10 min via GitHub Actions).

Per tijdslot (uit config.json + tijden van posts in de wachtrij) wordt bepaald wat er geplaatst wordt:
1. de post die voor dat slot gepland staat, als die goedgekeurd is
   (of nog geen besluit heeft en 'automatisch plaatsen' aan staat);
2. anders (afgekeurd of geen post): een reservepost die goedgekeurd is
   (of nog geen besluit heeft en 'automatisch plaatsen' aan staat).
Zo wordt er nooit een slot overgeslagen.

Verder:
- Maximaal één post per run, en minimaal `min_gap_minutes` tussen twee posts.
- Een slot dat meer dan `max_late_hours` geleden is, wordt niet meer ingehaald.
- Elk slot krijgt een vaste kleine afwijking (`jitter_minutes`), zodat posts niet exact op de minuut komen.
- Na 3 mislukte pogingen voor een post wordt die opgegeven (data/errors/<id>.json).
- Koppelingsfouten (token) worden gemeld in data/errors/_auth.json; posts worden dan niet opgegeven.
"""
import datetime as dt, glob, os, sys, time
import json
from originality import check as originality_check
from common import (CONFIG, DATA, ROOT, TZ, IGError, auto_approve, decision, eligible, ig, ig_user, jitter, load, now,
                    pages_url, published, save, slots_for, url_ok)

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


def recent_audio(n=15):
    recs = []
    for f in glob.glob(os.path.join(DATA, "published", "*.json")):
        r = load(os.path.relpath(f, ROOT)) or {}
        if r.get("audio_id"):
            recs.append((r.get("published_at", ""), r["audio_id"]))
    return {a for _, a in sorted(recs)[-n:]}


# muziek die niet bij een Nederlands account/het moment past
SKIP_WORDS = ("thanksgiving", "halloween", "4th of july", "independence", "birthday", "verjaardag",
              "valentine", "easter", "pasen", "wedding",
              "shit", "fuck", "bitch", "nigga", "dick", "pussy", "kill", "drug")

# Seizoensmuziek alleen binnen het eigen venster (maand, dag) t/m (maand, dag)
SEASONAL = [
    (("sinterklaas", "sint ", "sint-", "piet", "pakjes", "hij komt", "zie ginds", "schoentje", "stoomboot"), (11, 10), (12, 5)),
    (("christmas", "kerst", "xmas", "x-mas", "santa", "jingle", "sleigh", "mistletoe", "noel", "navidad",
      "rudolph", "reindeer", "holly", "jolly", "feliz"), (12, 6), (12, 26)),
    (("new year", "nieuwjaar", "auld lang", "oud en nieuw", "oudejaar"), (12, 27), (1, 2)),
]


def in_window(today, start, end):
    t = (today.month, today.day)
    return start <= t <= end if start <= end else (t >= start or t <= end)


def audio_ok(a, today):
    text = f" {(a.get('title') or '')} {(a.get('display_artist') or a.get('artist') or '')} ".lower()
    if any(w in text for w in SKIP_WORDS):
        return False
    for words, start, end in SEASONAL:
        if any(w in text for w in words) and not in_window(today, start, end):
            return False
    return True


def pick_audio(uid, post=None):
    """Kies trending muziek die bij de datum past (geen Sinterklaas na 5 december e.d.),
    liefst passend bij de sfeer van de post (veld "music": trefwoorden) en niet recent gebruikt."""
    if not CONFIG.get("reel_music", True):
        return None
    try:
        r = ig("GET", "ig_audio", TOKEN, audio_type="music", user_id=uid)
    except IGError as e:
        print("geen muzieklijst beschikbaar:", e)
        return None
    today = now().date()
    items = []
    for a in (r.get("data") or r.get("audio") or []):
        aid = a.get("audio_id") or a.get("id")
        explicit = a.get("is_explicit") or a.get("explicit")
        if aid and not explicit and audio_ok(a, today):
            items.append(dict(a, id=str(aid)))
        elif aid:
            print("muziek overgeslagen:", a.get("display_artist") or a.get("artist"), "–", a.get("title"))
    used = recent_audio()
    hints = [h.lower() for h in ((post or {}).get("music") or [])]

    def score(a):
        text = f"{a.get('title') or ''} {a.get('display_artist') or a.get('artist') or ''}".lower()
        return (sum(h in text for h in hints), a["id"] not in used)

    if not items:
        return None
    best = max(items, key=score)  # bij gelijke score blijft de volgorde van Instagram (meest trending eerst)
    return best


def create(uid, p, base, info):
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
        audio = pick_audio(uid, p)
        cid = None
        if audio:
            conf = {"audio_id": str(audio["id"]), "audio_volume": CONFIG.get("music_volume", 70), "video_volume": 1}
            try:
                cid = ig("POST", f"{uid}/media", TOKEN, media_type="REELS", video_url=video, caption=cap,
                         share_to_feed="true", audio_configuration=json.dumps(conf), **extra)["id"]
                info["audio_id"] = str(audio["id"])
                info["audio_title"] = " – ".join(x for x in (audio.get("display_artist") or audio.get("artist"),
                                                              audio.get("title")) if x) or None
            except IGError as e:
                print("muziek toevoegen lukte niet, zonder muziek verder:", e)
        if not cid:
            try:
                cid = ig("POST", f"{uid}/media", TOKEN, media_type="REELS", video_url=video, caption=cap,
                         share_to_feed="true", **extra)["id"]
            except IGError:
                cid = ig("POST", f"{uid}/media", TOKEN, media_type="REELS", video_url=video, caption=cap)["id"]
    wait_ready(cid)
    return cid


def slot_dt(key):
    return dt.datetime.fromisoformat(key.replace(" ", "T")).replace(tzinfo=TZ)


def main():
    q = load("data/queue.json", {"posts": []})["posts"]
    t = now()
    gap = dt.timedelta(minutes=CONFIG.get("min_gap_minutes", 120))
    late = dt.timedelta(hours=CONFIG.get("max_late_hours", 12))
    auto = auto_approve()
    by_id = {p["id"]: p for p in q}

    # wat is al geplaatst, en op welk slot?
    used_slots, used_ids, last = set(), set(), None
    for f in glob.glob(os.path.join(DATA, "published", "*.json")):
        pid = os.path.basename(f)[:-5]
        pub = load(os.path.relpath(f, ROOT))
        used_ids.add(pid)
        slot = pub.get("slot") or (f"{by_id[pid]['date']} {by_id[pid]['time']}" if pid in by_id and by_id[pid].get("date") else None)
        if slot:
            used_slots.add(slot)
        pt = dt.datetime.fromisoformat(pub["published_at"])
        last = pt if not last or pt > last else last

    # alle slots die nu aan de beurt zijn
    keys = set()
    for d in (t.date() - dt.timedelta(days=1), t.date()):
        keys |= {f"{d.isoformat()} {s}" for s in slots_for(d)}
    keys |= {f"{p['date']} {p['time']}" for p in q if p.get("date")}
    start = CONFIG.get("start_date", "0000-00-00")
    due = sorted(k for k in keys if k not in used_slots and k >= start
                 and slot_dt(k) + dt.timedelta(minutes=jitter(k)) <= t and t - slot_dt(k) <= late)
    if not due:
        print("niets te plaatsen")
        return

    def gave_up(p):
        return (load(f"data/errors/{p['id']}.json", {}) or {}).get("gave_up")

    reserves = [p for p in q if p.get("reserve") and p["id"] not in used_ids and p.get("media") and not gave_up(p)]
    for key in due:
        planned_all = [p for p in q if p.get("date") and f"{p['date']} {p['time']}" == key and p["id"] not in used_ids]
        planned = [p for p in planned_all if not gave_up(p)]
        choice = next((p for p in planned if decision(p["id"]) == "approved" and p.get("media")), None) \
            or next((p for p in planned if eligible(p, auto) and p.get("media")), None)
        replaces = None
        if not choice and not planned_all and t - slot_dt(key) > dt.timedelta(minutes=90):
            # leeg slot dat al lang voorbij is (bv. na een roosterwijziging): niet alsnog vullen met een reserve
            print(f"slot {key}: leeg en al voorbij, overgeslagen")
            continue
        if not choice:
            choice = next((r for r in reserves if decision(r["id"]) == "approved"), None) \
                or next((r for r in reserves if eligible(r, auto)), None)
            replaces = planned_all[0]["id"] if planned_all else None
            if not choice:
                print(f"slot {key}: niets beschikbaar (geen goedgekeurde post of reserve)")
                continue
            print(f"slot {key}: reservepost {choice['id']} wordt gebruikt")

        errf = f"data/errors/{choice['id']}.json"
        err = load(errf, {"attempts": 0})
        copy_hit = originality_check(choice)
        if copy_hit:  # laatste vangnet: nooit iets plaatsen dat op een ander account lijkt
            save(errf, dict(err, gave_up=True, message=f"Niet geplaatst: lijkt te veel op een ander account – {copy_hit}",
                            at=now().isoformat(timespec="seconds")))
            print("geblokkeerd door kopieercheck:", choice["id"], copy_hit)
            return
        if last and t - last < gap:
            print(f"wacht: vorige post was {t - last} geleden")
            return
        offline = [m for m in choice["media"] if not url_ok(pages_url() + m)]
        if offline:
            print("media nog niet online (GitHub Pages bouwt nog?), volgende run opnieuw:", offline[0])
            return
        how = "goedgekeurd" if decision(choice["id"]) == "approved" else "automatisch (geen besluit)"
        print(f"plaatsen op slot {key}: {choice['id']} [{how}]")
        if DRY:
            return
        try:
            uid = ig_user(TOKEN)
            # vangnet tegen dubbel plaatsen: staat deze caption de afgelopen 2 dagen al op Instagram?
            recent = ig("GET", f"{uid}/media", TOKEN, fields="id,caption,timestamp,permalink", limit="15").get("data", [])
            same = next((m for m in recent if (m.get("caption") or "").strip() == choice["caption"].strip()), None)
            if same:
                save(f"data/published/{choice['id']}.json", dict(media_id=same["id"], permalink=same.get("permalink"),
                     published_at=now().isoformat(timespec="seconds"), slot=key, how="al geplaatst (dubbel voorkomen)"))
                print("staat al online, niet opnieuw geplaatst:", same.get("permalink"))
                return
            extra_info = {}
            cid = create(uid, choice, pages_url(), extra_info)
            try:
                mid = ig("POST", f"{uid}/media_publish", TOKEN, creation_id=cid)["id"]
            except Exception:
                time.sleep(20)
                recent = ig("GET", f"{uid}/media", TOKEN, fields="id,caption", limit="5").get("data", [])
                hit = next((m for m in recent if (m.get("caption") or "").strip() == choice["caption"].strip()), None)
                if not hit:
                    raise
                mid = hit["id"]
                print("melding van Instagram, maar post staat wel online:", mid)
            info = ig("GET", mid, TOKEN, fields="permalink,timestamp")
            rec = dict(media_id=mid, permalink=info.get("permalink"), published_at=now().isoformat(timespec="seconds"),
                       slot=key, how=how, **extra_info)
            if replaces:
                rec["replaces"] = replaces
            save(f"data/published/{choice['id']}.json", rec)
            for f in (os.path.join(ROOT, errf), os.path.join(DATA, "errors", "_auth.json")):
                if os.path.exists(f):
                    os.remove(f)
            print("geplaatst:", mid, info.get("permalink"))
        except IGError as e:
            if "OAuth" in str(e) or "access token" in str(e).lower():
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
