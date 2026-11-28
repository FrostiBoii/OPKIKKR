#!/usr/bin/env python3
"""Kopieercheck: lijkt een OPKIKKR-post te veel op een post van een gevolgd account?

Gebruik: python3 tools/originality.py            (controleert alle posts die nog niet geplaatst zijn)
         python3 tools/originality.py --all      (alle posts)
Exitcode 1 als er iets te veel lijkt; die posts moeten herschreven worden.

Vergelijking per zin (genormaliseerd): woord-trigram-overlap en tekstgelijkenis.
"""
import difflib, re, sys
from common import load, published

STOP_MIN_WORDS = 4         # korte zinnetjes ("Ik niet.") niet vergelijken
SIM_LIMIT = 0.72           # tekstgelijkenis per zin
TRIGRAM_LIMIT = 0.5        # aandeel van onze trigrammen dat ook bij de ander voorkomt


def norm(t):
    t = re.sub(r"#\w+|@\w+|https?://\S+", " ", (t or "").lower().replace("|", " "))
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# standaard oproepen die iedereen gebruikt: niet als kopie tellen
GENERIC = re.compile(r"^(tag (iemand|je|een)|stuur (dit|deze)|sla (dit|deze|op)|deel (dit|deze)|wie herkent|herken je|"
                     r"link in (de )?bio|shop (je|het)|volg (ons|voor)|reageer|laat (het|een) )")


def sentences(t):
    out = []
    for x in re.split(r"[.!?\n]+", t or ""):
        s = norm(x)
        if len(s.split()) >= STOP_MIN_WORDS and not GENERIC.match(s):
            out.append(s)
    return out


def trigrams(s):
    w = s.split()
    return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}


def post_text(p):
    parts = []
    if p["format"] == "post":
        parts += [p.get("main", ""), p.get("sub", "")]
    elif p["format"] == "reel":
        parts += p.get("lines", [])
    else:
        parts += [s.get("main", "") + ". " + s.get("sub", "") for s in p.get("slides", [])]
    parts.append((p.get("caption") or "").split("#")[0])
    return "\n".join(parts)


def competitor_texts():
    comp = load("data/competitors.json") or {}
    out = []
    for name, acc in (comp.get("accounts") or {}).items():
        for cp in acc.get("posts", []) if acc.get("ok") else []:
            out.append((name, cp.get("permalink"), cp.get("caption", "")))
    return out


def check(p, others=None):
    """Geeft None als het origineel genoeg is, anders een beschrijving van de overeenkomst."""
    others = competitor_texts() if others is None else others
    mine = sentences(post_text(p))
    for name, link, txt in others:
        theirs = sentences(txt)
        tri_theirs = set().union(*[trigrams(s) for s in theirs]) if theirs else set()
        for s in mine:
            tri = trigrams(s)
            if tri and len(tri & tri_theirs) / len(tri) >= TRIGRAM_LIMIT:
                return f"zin '{s}' overlapt sterk met @{name} ({link})"
            for o in theirs:
                if difflib.SequenceMatcher(None, s, o).ratio() >= SIM_LIMIT:
                    return f"zin '{s}' lijkt op '{o}' van @{name} ({link})"
    return None


def main():
    q = load("data/queue.json", {"posts": []})["posts"]
    others = competitor_texts()
    bad = 0
    for p in q:
        if "--all" not in sys.argv and published(p["id"]):
            continue
        hit = check(p, others)
        if hit:
            bad += 1
            print(f"TE VEEL OVEREENKOMST {p['id']}: {hit}")
    print(f"{bad} post(s) moeten herschreven worden" if bad else "Alles origineel ✓")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
