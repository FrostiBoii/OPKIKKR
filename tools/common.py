"""Gedeelde hulpfuncties: Instagram-API, bestanden, tijd."""
import datetime as dt, hashlib, json, os, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
TZ = ZoneInfo(CONFIG.get("timezone", "Europe/Amsterdam"))

API = os.environ.get("IG_API_BASE", "https://graph.instagram.com")
VERSION = os.environ.get("GRAPH_VERSION", CONFIG.get("graph_version", "v25.0"))


def now():
    return dt.datetime.now(TZ)


def load(path, default=None):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return default
    with open(p) as fh:
        return json.load(fh)


def save(path, obj):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)


def pages_url():
    if os.environ.get("PAGES_URL"):
        return os.environ["PAGES_URL"].rstrip("/") + "/"
    owner, repo = os.environ["GITHUB_REPOSITORY"].split("/")
    return f"https://{owner.lower()}.github.io/{repo}/"


def decision(pid):
    """'approved', 'rejected' of None (nog geen besluit)."""
    for st in ("approved", "rejected"):
        if os.path.exists(os.path.join(DATA, "decisions", f"{pid}.{st}.json")):
            return st
    return None


def published(pid):
    return load(f"data/published/{pid}.json")


DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def slots_for(day):
    """Tijdsloten voor een datum; tijdens de opwarmperiode van een nieuw account minder posts."""
    wu = CONFIG.get("warmup_until")
    if wu and day.isoformat() <= wu and CONFIG.get("slots_warmup"):
        return CONFIG["slots_warmup"][DAYS[day.weekday()]]
    return CONFIG["slots"][DAYS[day.weekday()]]


def jitter(pid):
    """Vaste, per post verschillende afwijking in minuten, zodat posts niet exact op de minuut verschijnen."""
    lo, hi = CONFIG.get("jitter_minutes", [0, 0])
    return lo + int(hashlib.md5(pid.encode()).hexdigest(), 16) % (hi - lo + 1) if hi > lo else 0


def scheduled(p):
    return dt.datetime.fromisoformat(f"{p['date']}T{p['time']}").replace(tzinfo=TZ)


class IGError(Exception):
    pass


def ig(method, path, token, **params):
    url = f"{API}/{VERSION}/{path.lstrip('/')}" if not path.startswith("http") else path
    params["access_token"] = token
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code >= 500 and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            try:
                msg = json.loads(body).get("error", {}).get("message", body)
            except ValueError:
                msg = body
            raise IGError(f"{e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 2:
                time.sleep(5)
                continue
            raise IGError(str(e))


def url_ok(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False
