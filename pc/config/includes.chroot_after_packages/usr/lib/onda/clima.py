#!/usr/bin/python3 -I
"""El clima de Open-Meteo, sin cuenta ni clave. De la PC solo sale la ciudad elegida.

clima.py busca NOMBRE | pon LAT LON NOMBRE | trae [ya]
"""
import configparser, json, os, subprocess, sys, time, urllib.parse, urllib.request
RC = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "ondarc"); G = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "onda/clima.json")
class Mal(Exception): pass
def web(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Onda"}), timeout=8) as r: return json.loads(r.read(400000))
    except (OSError, ValueError): raise Mal("Sin internet no puedo mirar el cielo") from None
def lugar():
    c = configparser.ConfigParser(interpolation=None, strict=False); c.optionxform = str
    try: c.read(RC, encoding="utf-8"); a, o = json.loads(c["Clima"]["lugar"].strip('"').replace("\\", "")); return float(a), float(o), c["Clima"].get("ciudad", "").strip('"')
    except (KeyError, ValueError, TypeError, configparser.Error): return None
def busca(n):
    r = web("https://geocoding-api.open-meteo.com/v1/search?count=6&language=es&name=" + urllib.parse.quote(n)).get("results") or []
    return {"l": [{"n": x["name"], "de": ", ".join(filter(None, [x.get("admin1"), x.get("country")])), "la": x["latitude"], "lo": x["longitude"]} for x in r]}
def pon(a, o, n):
    a, o = float(a), float(o)
    for k, v in (("ciudad", n[:80]), ("lugar", json.dumps([a, o]))): subprocess.run(["kwriteconfig6", "--file", "ondarc", "--group", "Clima", "--key", k, "--notify", v], timeout=10)
    return trae(True)
def trae(ya=False):
    l = lugar()
    if not l: return {"sin": True}
    try:
        with open(G) as f: d = json.load(f)
        if d["de"] != [l[0], l[1]]: d = None
    except (OSError, ValueError, KeyError, TypeError): d = None
    if d and not ya and time.time() - d["en"] < 900: return d
    q = f"https://api.open-meteo.com/v1/forecast?latitude={l[0]}&longitude={l[1]}&timezone=auto&forecast_days=7&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,is_day&hourly=temperature_2m,weather_code,precipitation_probability,is_day&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset,uv_index_max"
    try: x = web(q); d = {"de": [l[0], l[1]], "ciudad": l[2], "en": time.time(), "ahora": x["current"], "horas": x["hourly"], "dias": x["daily"]}
    except (Mal, KeyError):
        if d: return {**d, "viejo": True}
        raise Mal("Sin internet no puedo mirar el cielo") from None
    os.makedirs(os.path.dirname(G), exist_ok=True)
    with open(G + ".n", "w") as f: json.dump(d, f)
    os.replace(G + ".n", G); return d
def main(a):
    if len(a) == 2 and a[0] == "busca": return busca(a[1])
    if len(a) == 4 and a[0] == "pon": return pon(*a[1:])
    if a[:1] == ["trae"]: return trae("ya" in a)
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except (Mal, ValueError) as e: print(json.dumps({"error": str(e) if isinstance(e, Mal) else "Eso no lo entendí"}, ensure_ascii=False)); sys.exit(1)
