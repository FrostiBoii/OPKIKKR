#!/usr/bin/env python3
"""Verlengt het Meta-token (long-lived user token, ± 60 dagen) en slaat het nieuwe op als GitHub-secret IG_TOKEN.

Nodig (GitHub-secrets): IG_TOKEN, FB_APP_ID, FB_APP_SECRET, GH_PAT ('Secrets: read & write' op deze repository).
Schrijft data/token_status.json (zonder het token zelf) zodat de app en de dagelijkse taak kunnen waarschuwen.
"""
import base64, json, os, urllib.request
from nacl import encoding, public
from common import IGError, ig, now, save

TOKEN, PAT, REPO = os.environ["IG_TOKEN"], os.environ["GH_PAT"], os.environ["GITHUB_REPOSITORY"]
APP_ID, APP_SECRET = os.environ.get("FB_APP_ID", ""), os.environ.get("FB_APP_SECRET", "")


def gh(method, path, body=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}", method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {PAT}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode()
        return json.loads(txt) if txt else {}


def main():
    t = now()
    try:
        info = ig("GET", "debug_token", f"{APP_ID}|{APP_SECRET}", input_token=TOKEN).get("data", {})
        if info.get("expires_at") == 0:
            save("data/token_status.json", {"ok": True, "checked": t.isoformat(timespec="seconds"), "valid_days": None,
                                            "note": "token verloopt niet"})
            print("token verloopt niet; niets te doen")
            return
        r = ig("GET", "oauth/access_token", TOKEN, grant_type="fb_exchange_token", client_id=APP_ID,
               client_secret=APP_SECRET, fb_exchange_token=TOKEN)
    except IGError as e:
        save("data/token_status.json", {"ok": False, "checked": t.isoformat(timespec="seconds"), "message": str(e)})
        print("verlengen mislukt:", e)
        return
    key = gh("GET", "actions/secrets/public-key")
    sealed = public.SealedBox(public.PublicKey(key["key"].encode(), encoding.Base64Encoder())).encrypt(
        r["access_token"].encode())
    gh("PUT", "actions/secrets/IG_TOKEN", {"encrypted_value": base64.b64encode(sealed).decode(), "key_id": key["key_id"]})
    days = round(r.get("expires_in", 0) / 86400) if r.get("expires_in") else None
    save("data/token_status.json", {"ok": True, "checked": t.isoformat(timespec="seconds"), "valid_days": days})
    print(f"token verlengd ({days} dagen)")


if __name__ == "__main__":
    main()
