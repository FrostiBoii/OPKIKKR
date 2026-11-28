#!/usr/bin/env python3
"""Na elke wijziging aan docs/index.html draaien: zet een nieuw versienummer zodat de app op de telefoon zichzelf ververst."""
import hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "docs", "index.html")
s = open(p).read()
base = re.sub(r"const APP_VERSION = '[^']*';", "const APP_VERSION = '';", s)
v = hashlib.md5(base.encode()).hexdigest()[:10]
open(p, "w").write(re.sub(r"const APP_VERSION = '[^']*';", f"const APP_VERSION = '{v}';", s))
json.dump({"version": v}, open(os.path.join(ROOT, "docs", "version.json"), "w"))
print("app-versie", v)
