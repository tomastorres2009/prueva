#!/usr/bin/python3 -I
"""Tasas de cambio para la calculadora. Se bajan una vez al dia y quedan guardadas para usarlas sin internet. JSON {en, t: {USD: 1, COP: ...}}"""
import json, os, sys, time, urllib.request
F = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "onda/monedas.json")
def lee():
    try:
        with open(F) as f: d = json.load(f)
        return d if d["t"]["USD"] == 1 else None
    except (OSError, ValueError, KeyError, TypeError): return None
d = lee()
if not d or time.time() - d["bajada"] > 43200:
    try:
        with urllib.request.urlopen(urllib.request.Request("https://open.er-api.com/v6/latest/USD", headers={"User-Agent": "Onda"}), timeout=8) as r: x = json.loads(r.read(200000))
        t = {k: float(v) for k, v in x["rates"].items() if len(k) == 3 and k.isalpha() and float(v) > 0}
        if t.get("USD") == 1:
            d = {"en": x["time_last_update_unix"], "bajada": time.time(), "t": t}; os.makedirs(os.path.dirname(F), exist_ok=True)
            with open(F + ".n", "w") as f: json.dump(d, f)
            os.replace(F + ".n", F)
    except (OSError, ValueError, KeyError, TypeError, AttributeError): pass
print(json.dumps(d or {"error": "Sin internet no puedo traer las tasas"}, ensure_ascii=False))
