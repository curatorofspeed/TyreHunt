#!/usr/bin/env python3
"""Re-stamp the translation version in index.html after editing i18n/*.json.

The app keeps the hunter's language in localStorage per version (I18N_V), so a
dictionary edit only reaches returning hunters once the version changes. The
version is the first 10 hex chars of sha1 over all dictionaries (sorted keys),
and it appears twice in index.html: the head prefetch (`var V = "..."`) and the
engine (`I18N_V = "..."`).

Usage (from the repo root):  python3 tools/i18n_stamp.py
"""
import hashlib, json, os, re, sys

LANGS = ["fr", "es", "de", "it", "pt", "ja", "th", "ar"]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dicts = {}
for l in LANGS:
    with open(os.path.join(root, "i18n", l + ".json"), encoding="utf-8") as f:
        dicts[l] = json.load(f)
ver = hashlib.sha1(json.dumps(dicts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]

path = os.path.join(root, "index.html")
h = open(path, encoding="utf-8").read()
pats = [r'(var V = ")([0-9a-f]{10})(", L = )', r'(I18N_V = ")([0-9a-f]{10})(";)']
for p in pats:
    if len(re.findall(p, h)) != 1:
        sys.exit("version marker not found exactly once: " + p)
old = [re.search(p, h).group(2) for p in pats]
for p in pats:
    h = re.sub(p, lambda m: m.group(1) + ver + m.group(3), h)
open(path, "w", encoding="utf-8").write(h)
print("i18n version", ver, "(was " + ", ".join(sorted(set(old))) + ")" if old != [ver, ver] else "unchanged")
