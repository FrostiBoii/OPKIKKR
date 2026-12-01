"""Gedeelde hulpfuncties: Instagram-API (via Facebook-login, graph.facebook.com), bestanden, tijd."""
import datetime as dt, hashlib, json, os, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
TZ = ZoneInfo(CONFIG.get("timezone", "Europe/Amsterdam"))

API = os.environ.get("IG_API_BASE", "https://graph.facebook.com")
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


def auto_approve():
    """Instelling uit de app (data/settings.json); anders de standaard uit config.json."""
    st = load("data/settings.json", {}) or {}
    return st.get("auto_approve", CONFIG.get("auto_approve_default", True))


def eligible(p, auto=None):
    """Mag deze post geplaatst worden? Goedgekeurd, of nog geen besluit terwijl automatisch plaatsen aan staat."""
    d = decision(p["id"])
    if d == "approved":
        return True
    if d == "rejected":
        return False
    return auto_approve() if auto is None else auto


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
    # nooit automatisch herhalen bij plaatsen: Instagram geeft soms een fout terwijl de post wél online staat
    safe_retry = not path.rstrip('/').endswith('media_publish')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code >= 500 and attempt < 2 and safe_retry:
                time.sleep(5 * (attempt + 1))
                continue
            try:
                msg = json.loads(body).get("error", {}).get("message", body)
            except ValueError:
                msg = body
            raise IGError(f"{e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 2 and safe_retry:
                time.sleep(5)
                continue
            raise IGError(str(e))


_UID = {}


def ig_user(token):
    """Instagram-account-ID dat aan de Facebook-pagina gekoppeld is (eventueel vast via secret IG_USER_ID)."""
    if os.environ.get("IG_USER_ID") or CONFIG.get("ig_user_id"):
        return os.environ.get("IG_USER_ID") or CONFIG["ig_user_id"]
    if token in _UID:
        return _UID[token]
    uid = None
    try:
        pages = ig("GET", "me/accounts", token, fields="name,instagram_business_account{id,username}").get("data", [])
        want = CONFIG.get("account", "").lower()
        accs = [p["instagram_business_account"] for p in pages if p.get("instagram_business_account")]
        acc = next((a for a in accs if a.get("username", "").lower() == want), accs[0] if accs else None)
        uid = acc and acc["id"]
    except IGError:
        pass
    if not uid:  # misschien is het een pagina-token
        me = ig("GET", "me", token, fields="instagram_business_account{id,username}")
        uid = (me.get("instagram_business_account") or {}).get("id")
    if not uid:
        raise IGError("Geen Instagram-account gevonden dat aan een Facebook-pagina gekoppeld is (OAuth-koppeling controleren)")
    _UID[token] = uid
    return uid


def url_ok(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False
