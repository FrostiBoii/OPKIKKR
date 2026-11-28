#!/usr/bin/env python3
"""Verlengt het Instagram-token (geldig 60 dagen) en slaat het nieuwe token op als GitHub-secret IG_TOKEN.

Nodig: secrets IG_TOKEN en GH_PAT (fine-grained token met 'Secrets: read & write' op deze repository).
Schrijft data/token_status.json (zonder het token zelf) zodat de app kan waarschuwen.
"""
import base64, json, os, urllib.request
from nacl import encoding, public
from common import IGError, ig, now, save, API

TOKEN, PAT, REPO = os.environ["IG_TOKEN"], os.environ["GH_PAT"], os.environ["GITHUB_REPOSITORY"]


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
        r = ig("GET", f"{API}/refresh_access_token", TOKEN, grant_type="ig_refresh_token")
    except IGError as e:
        save("data/token_status.json", {"ok": False, "checked": t.isoformat(timespec="seconds"), "message": str(e)})
        print("verlengen mislukt:", e)
        return
    key = gh("GET", "actions/secrets/public-key")
    sealed = public.SealedBox(public.PublicKey(key["key"].encode(), encoding.Base64Encoder())).encrypt(
        r["access_token"].encode())
    gh("PUT", "actions/secrets/IG_TOKEN", {"encrypted_value": base64.b64encode(sealed).decode(), "key_id": key["key_id"]})
    days = round(r.get("expires_in", 0) / 86400)
    save("data/token_status.json", {"ok": True, "checked": t.isoformat(timespec="seconds"), "valid_days": days})
    print(f"token verlengd, nog {days} dagen geldig")


if __name__ == "__main__":
    main()
