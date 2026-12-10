#!/usr/bin/env python3
"""Overzicht voor de dagelijkse AI-taak: prestaties, besluiten, fouten en lege planningsplekken.

Gebruik: python3 tools/analyse.py           (overzicht)
         python3 tools/analyse.py --texts   (alle eerdere teksten, om herhaling te voorkomen)
"""
import subprocess
import datetime as dt, json, sys
from collections import defaultdict
import glob, os
from common import CONFIG, DATA, DAYS, ROOT, auto_approve, decision, load, now, published, scheduled, slots_for

W = CONFIG.get("score_weights", {"likes": 1, "comments": 2, "shares": 3, "saved": 2, "follows": 5})


def video_seconds(p):
    for m in p.get("media") or []:
        if m.endswith(".mp4"):
            try:
                out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      os.path.join(ROOT, "docs", m)], capture_output=True, text=True).stdout
                return float(out.strip())
            except Exception:
                return None


def reel_watch(p, s):
    """Kijktijd van een reel: gemiddeld aantal seconden en welk deel van de video dat is."""
    if p["format"] != "reel":
        return {}
    avg = s.get("ig_reels_avg_watch_time")
    out = {"kijktijd_sec": round(avg / 1000, 1) if avg else None, "skip_rate_pct": s.get("reels_skip_rate")}
    dur = video_seconds(p)
    if avg and dur:
        out["uitgekeken_pct"] = round(min(avg / 1000 / dur, 1) * 100)
    return out


def score(s):
    if not s or not s.get("reach"):
        return None
    return sum((s.get(k) or 0) * w for k, w in W.items()) / s["reach"]


def text_of(p):
    if p["format"] == "post":
        return f"{p['main']} / {p.get('sub', '')}"
    if p["format"] == "reel":
        if p.get("style") == "chat":
            return " / ".join(m["tekst"] for m in p.get("chat", []))
        if p.get("style") == "lijst":
            return " / ".join([p.get("titel", "")] + list(p.get("items", [])))
        return " / ".join(p.get("lines", []))
    return " / ".join(s["main"] for s in p["slides"])


def state(p, t):
    if published(p["id"]):
        return "published"
    err = load(f"data/errors/{p['id']}.json")
    if err and err.get("gave_up"):
        return "failed"
    d = decision(p["id"])
    if d:
        return d
    if p.get("reserve"):
        return "reserve"
    if p.get("retired") or not p.get("date"):
        return "retired"
    if t - scheduled(p) > dt.timedelta(hours=CONFIG.get("max_late_hours", 12)):
        return "expired"
    return "pending"


def published_records():
    recs = {}
    for f in glob.glob(os.path.join(DATA, "published", "*.json")):
        recs[os.path.basename(f)[:-5]] = load(os.path.relpath(f, ROOT))
    return recs


def main():
    q = load("data/queue.json", {"posts": []})["posts"]
    by_id = {p["id"]: p for p in q}
    stats = load("data/stats.json", {"posts": {}})
    t = now()
    if "--texts" in sys.argv:
        for p in sorted(q, key=lambda p: (p.get("date") or "9999", p.get("time") or "")):
            print(f"{p.get('date') or 'reserve   '} {p['type']:<9} {p['format']:<8} {text_of(p).replace('|', ' ')}")
        return

    out = {"nu": t.isoformat(timespec="minutes"), "account": stats.get("account"),
           "volgers_historie": stats.get("followers_history", [])[-14:]}

    rows = []
    for p in q:
        s = stats.get("posts", {}).get(p["id"])
        if s:
            rows.append(dict(id=p["id"], type=p["type"], format=p["format"], slot=s.get("time") or p.get("time"),
                             reserve=bool(p.get("reserve")), trend=p.get("trend"),
                             tekst=text_of(p).replace("|", " "), uren_online=s.get("age_hours"),
                             reach=s.get("reach"), likes=s.get("likes"), comments=s.get("comments"),
                             shares=s.get("shares"), saved=s.get("saved"), follows=s.get("follows"),
                             stijl=(p.get("style") or "tekst") if p["format"] == "reel" else None,
                             **reel_watch(p, s),
                             score=round(score(s), 4) if score(s) is not None else None))
    out["posts_met_cijfers"] = sorted(rows, key=lambda r: r["score"] or 0, reverse=True)

    mature = [r for r in rows if r["score"] is not None and (r["uren_online"] or 0) >= 24]
    def group(key):
        g = defaultdict(list)
        for r in mature:
            g[key(r)].append(r)
        return {k: {"posts": len(v), "gem_score": round(sum(x["score"] for x in v) / len(v), 4),
                    "gem_bereik": round(sum(x["reach"] or 0 for x in v) / len(v))} for k, v in
                sorted(g.items(), key=lambda kv: -sum(x["score"] for x in kv[1]) / len(kv[1]))}
    out["per_type"] = group(lambda r: r["type"])
    out["per_formaat"] = group(lambda r: r["format"])
    out["per_type_en_formaat"] = group(lambda r: f"{r['type']} + {r['format']}")
    out["per_tijdslot"] = group(lambda r: r["slot"])
    out["per_trend"] = group(lambda r: "met trend" if r.get("trend") else "zonder trend")
    # reels per vorm (tekst / chat / lijst), met gemiddelde kijktijd: zegt of de opening pakt
    rs = defaultdict(list)
    for r in mature:
        if r["format"] == "reel":
            rs[r.get("stijl") or "tekst"].append(r)
    def avg(v, k):
        xs = [x[k] for x in v if x.get(k) is not None]
        return round(sum(xs) / len(xs), 1) if xs else None
    out["per_reelvorm"] = {k: {"posts": len(v), "gem_bereik": avg(v, "reach"), "gem_kijktijd_sec": avg(v, "kijktijd_sec"),
                               "gem_uitgekeken_pct": avg(v, "uitgekeken_pct"), "gem_score": avg(v, "score")}
                           for k, v in rs.items()}
    need = CONFIG.get("min_mature_posts", 10)
    out["let_op"] = (f"{len(mature)} posts zijn >= 24 uur online en tellen mee in de groepen; jongere posts nog niet. "
                     + ("Genoeg data om bij te sturen." if len(mature) >= need else f"Nog geen conclusies trekken (minimaal {need} nodig)."))
    wu = CONFIG.get("warmup_until")
    if wu and t.date().isoformat() <= wu:
        out["opwarmperiode"] = f"Nieuw account: tot en met {wu} maximaal 1 post per dag en max. 3 hashtags per caption."

    states = {p["id"]: state(p, t) for p in q}
    pubs = published_records()
    pub_slots = {r.get("slot") for r in pubs.values() if r.get("slot")}
    pub_slots |= {f"{p['date']} {p['time']}" for p in q if p["id"] in pubs and p.get("date")}

    def replaced(p):
        return (any(x.get("replaces") == p["id"] for x in q) or any(r.get("replaces") == p["id"] for r in pubs.values())
                or (p.get("date") and f"{p['date']} {p['time']}" in pub_slots))
    out["besluiten"] = {
        "goedgekeurd": sum(1 for v in states.values() if v in ("approved", "published")),
        "afgekeurd": sum(1 for v in states.values() if v == "rejected"),
        "afgekeurd_met_reden": [dict(id=p["id"], tekst=text_of(p), reden=(load(f"data/decisions/{p['id']}.rejected.json") or {}).get("reason"),
                                     reserve=bool(p.get("reserve")), trend=p.get("trend"), al_vervangen=replaced(p))
                                for p in q if states[p["id"]] == "rejected"],
    }
    out["verlopen_zonder_besluit"] = [p["id"] for p in q if states[p["id"]] == "expired" and not replaced(p)]
    out["automatisch_plaatsen"] = auto_approve()
    res_ok = [p["id"] for p in q if p.get("reserve") and states[p["id"]] in ("reserve", "approved")]
    def age(pid):
        c = by_id[pid].get("created")
        return (t.replace(tzinfo=None) - dt.datetime.fromisoformat(c[:19])).days if c else None
    out["reserves"] = {"beschikbaar": res_ok, "leeftijd_dagen": {pid: age(pid) for pid in res_ok}, "doel": CONFIG.get("reserve_target", 3),
                       "aan_te_maken": max(0, CONFIG.get("reserve_target", 3) - len(res_ok)),
                       "gebruikt": [pid for pid, r in pubs.items() if by_id.get(pid, {}).get("reserve")]}
    out["fouten"] = {p["id"]: load(f"data/errors/{p['id']}.json") for p in q
                     if load(f"data/errors/{p['id']}.json")}
    if load("data/errors/_auth.json"):
        out["KOPPELINGSFOUT_INSTAGRAM"] = load("data/errors/_auth.json")
    out["wacht_op_goedkeuring"] = [p["id"] for p in q if states[p["id"]] == "pending"]
    comp = load("data/competitors.json") or {}
    out["concurrenten"] = {n: ({"volgers": v.get("followers"), "mediane_engagement": v.get("median_engagement")} if v.get("ok") else {"fout": v.get("error")})
                           for n, v in (comp.get("accounts") or {}).items()}
    out["concurrenten_top"] = [{k: p.get(k) for k in ("account", "x_gemiddeld", "type", "timestamp", "caption", "permalink")}
                               for p in comp.get("top_recent", [])[:10]]
    sent = set((load("data/alerts_sent.json") or {}).get("ids", []))
    out["uitschieters_nieuw"] = [a for a in stats.get("alerts", []) if a["id"] not in sent]
    if stats.get("error"):
        out["STATISTIEKEN_FOUT"] = stats["error"]
    tok = load("data/token_status.json")
    out["token"] = tok

    # lege plekken in de komende dagen
    taken = {(p["date"], p["time"]) for p in q if p.get("date") and states[p["id"]] in ("pending", "approved", "published")}
    taken |= {tuple(k.split(" ")) for k in pub_slots}
    free = []
    for d in range(CONFIG.get("plan_ahead_days", 3) + 1):
        day = (t + dt.timedelta(days=d)).date()
        for slot in slots_for(day):
            when = dt.datetime.fromisoformat(f"{day}T{slot}").replace(tzinfo=t.tzinfo)
            if when - t < dt.timedelta(hours=3):
                continue  # te kort dag: niet meer op tijd goed te keuren
            if (day.isoformat(), slot) not in taken:
                free.append(f"{day.isoformat()} {slot} ({DAYS[day.weekday()]})")
    out["lege_plekken_te_vullen"] = free
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
