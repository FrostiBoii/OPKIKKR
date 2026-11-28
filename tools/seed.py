#!/usr/bin/env python3
"""Zet de startcontent (week 1) in data/queue.json, verdeeld over de vaste tijdsloten uit config.json.

Gebruik: python3 tools/seed.py 2026-12-01
Posts met 'fixed_date' (bv. pakjesavond) komen op het eerste slot van die dag; vervalt als die dag al voorbij is.
"""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "data", "queue.json")
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def main():
    start = dt.date.fromisoformat(sys.argv[1])
    seed = json.load(open(os.path.join(ROOT, "tools", "week1_seed.json")))
    q = json.load(open(QUEUE)) if os.path.exists(QUEUE) else {"posts": []}
    taken = {(p["date"], p["time"]) for p in q["posts"]}

    def add(s, day, t):
        s = {k: v for k, v in s.items() if k not in ("day_offset", "slot_hint", "fixed_date")}
        pid = f"{day:%Y%m%d}-{t.replace(':', '')}-{s['type'].lower()}-{s['format']}"
        q["posts"].append(dict(id=pid, date=day.isoformat(), time=t, source="week1",
                               created=dt.datetime.now().isoformat(timespec="seconds"), **s))
        taken.add((day.isoformat(), t))

    rest = []
    for s in seed:
        if s.get("fixed_date"):
            day = dt.date.fromisoformat(s["fixed_date"])
            if day >= start:
                add(s, day, CONFIG["slots"][DAYS[day.weekday()]][0])
        else:
            rest.append(s)
    day = start
    while rest:
        for t in CONFIG["slots"][DAYS[day.weekday()]]:
            if rest and (day.isoformat(), t) not in taken:
                add(rest.pop(0), day, t)
        day += dt.timedelta(days=1)
    q["posts"].sort(key=lambda p: (p["date"], p["time"]))
    json.dump(q, open(QUEUE, "w"), ensure_ascii=False, indent=2)
    for p in q["posts"]:
        print(p["id"])


if __name__ == "__main__":
    main()
