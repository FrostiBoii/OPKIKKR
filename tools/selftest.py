#!/usr/bin/env python3
"""Zelftest van de Instagram-koppeling, zonder iets te plaatsen.

Maakt alleen 'containers' aan (concepten die Instagram na 24 uur weggooit) voor:
- een losse afbeelding
- een Reel met trending muziek
en controleert of Instagram ze kan verwerken. Er wordt NIETS gepubliceerd.
Resultaat in data/selftest.json.
"""
import json, os, time
from common import IGError, ig, ig_user, load, now, pages_url, save

TOKEN = os.environ.get("IG_TOKEN", "")


def status(cid, wait=300):
    t0 = time.time()
    while time.time() - t0 < wait:
        st = ig("GET", cid, TOKEN, fields="status_code,status")
        if st.get("status_code") in ("FINISHED", "ERROR", "EXPIRED"):
            return st
        time.sleep(10)
    return {"status_code": "TIMEOUT"}


def main():
    res = {"at": now().isoformat(timespec="seconds"), "checks": {}}
    q = load("data/queue.json", {"posts": []})["posts"]
    img = next(p for p in q if p["format"] == "post" and p.get("media"))
    reel = next(p for p in q if p["format"] == "reel" and p.get("media"))
    base = pages_url()

    def check(name, fn):
        try:
            res["checks"][name] = {"ok": True, **(fn() or {})}
        except Exception as e:  # noqa: BLE001
            res["checks"][name] = {"ok": False, "error": str(e)}
        print(name, res["checks"][name])

    uid = {}
    check("account", lambda: (uid.setdefault("id", ig_user(TOKEN)),
                              ig("GET", ig_user(TOKEN), TOKEN, fields="username"))[1])

    def image():
        cid = ig("POST", f"{uid['id']}/media", TOKEN, image_url=base + img["media"][0], caption="test")["id"]
        st = status(cid, 120)
        if st.get("status_code") != "FINISHED":
            raise IGError(f"afbeelding: {st}")
        return {"container": cid}
    check("afbeelding_container", image)

    audio = {}
    def music():
        r = ig("GET", "ig_audio", TOKEN, audio_type="music", user_id=uid["id"])
        items = [dict(a, id=a.get("audio_id") or a.get("id")) for a in (r.get("data") or r.get("audio") or [])]
        if not items:
            raise IGError(f"geen muziek ontvangen: {json.dumps(r)[:300]}")
        audio.update(items[0])
        return {"aantal": len(items), "voorbeelden": [f"{a.get('display_artist')} – {a.get('title')}" for a in items[:5]]}
    check("muzieklijst", music)

    def reel_with_music():
        video = base + next(m for m in reel["media"] if m.endswith(".mp4"))
        params = dict(media_type="REELS", video_url=video, caption="test", share_to_feed="true")
        if audio.get("id"):
            params["audio_configuration"] = json.dumps({"audio_id": str(audio["id"]), "audio_volume": 70, "video_volume": 1})
        cid = ig("POST", f"{uid['id']}/media", TOKEN, **params)["id"]
        st = status(cid, 300)
        if st.get("status_code") != "FINISHED":
            raise IGError(f"reel: {st}")
        return {"container": cid, "met_muziek": bool(audio.get("id"))}
    check("reel_container", reel_with_music)

    res["alles_ok"] = all(c["ok"] for c in res["checks"].values())
    save("data/selftest.json", res)
    print("KLAAR:", "alles werkt" if res["alles_ok"] else "er ging iets mis")


if __name__ == "__main__":
    main()
