#!/usr/bin/python3 -I
"""¿Ese juego anda en Onda? Junta lo que cuentan los jugadores (ProtonDB) y si el antitrampas deja entrar desde Linux. corre.py NOMBRE"""
import json, os, re, sys, time, unicodedata, urllib.parse, urllib.request
G = os.path.expanduser("~/.cache/onda"); plano = lambda t: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", re.sub(r"[™®©]", "", t).lower()).encode("ascii", "ignore").decode()).strip()
NOTA = {"native": ("bien", "Tiene versión para Linux"), "platinum": ("bien", "Anda perfecto"), "gold": ("bien", "Anda bien, a veces con un ajuste"), "silver": ("medio", "Anda, con fallas"), "bronze": ("mal", "Anda mal"), "borked": ("no", "No anda"), "pending": ("", "Casi nadie lo ha probado")}
FUERA = {"fortnite": "Epic no deja entrar desde Linux", "valorant": "Su antitrampas exige Windows", "league of legends": "Su antitrampas exige Windows", "roblox": "Bloquea Linux. A veces anda con Sober, de la Tienda", "free fire": "Es de celular. En Android de Onda puede abrir, con riesgo de bloqueo", "minecraft": "Anda perfecto. Instálalo desde la Tienda"}
def web(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent": "Mozilla/5.0 Onda"}), timeout=15) as r: return json.loads(r.read())
def trampas():
    f = G + "/antitrampas.json"
    try:
        if time.time() - os.path.getmtime(f) < 86400 * 3:
            with open(f, encoding="utf-8") as g: return json.load(g)
    except (OSError, ValueError): pass
    try: d = web("https://raw.githubusercontent.com/AreWeAntiCheatYet/AreWeAntiCheatYet/HEAD/games.json"); d = {plano(x["name"]): x.get("status", "") for x in d}
    except (OSError, ValueError, KeyError): return {}
    os.makedirs(G, exist_ok=True)
    with open(f, "w", encoding="utf-8") as g: json.dump(d, g)
    return d
def busca(q):
    v = []; p = plano(q)
    for k, t in FUERA.items():
        if p and (k in p or p in k): v.append({"nombre": k.title(), "que": "bien" if "perfecto" in t else "medio" if k == "free fire" else "no", "dice": t, "id": 0, "foto": ""})
    l = web("https://store.steampowered.com/api/storesearch/?l=spanish&cc=CO&term=" + urllib.parse.quote(q)).get("items", [])[:7]; at = trampas()
    for x in l:
        try: n = web(f"https://www.protondb.com/api/v1/reports/summaries/{x['id']}.json").get("tier", "pending")
        except (OSError, ValueError): n = "pending"
        if (x.get("platforms") or {}).get("linux") and n == "pending": n = "native"
        que, t = NOTA.get(n, NOTA["pending"]); p = plano(x["name"]); a = at.get(p) or next((s for k, s in at.items() if len(k) > 6 and p.startswith(k + " ")), "")
        if a in ("Denied", "Broken"): que, t = "no" if n in ("borked", "pending") else "medio", "Su antitrampas no deja jugar en línea desde Linux"
        v.append({"nombre": x["name"], "que": que, "dice": t, "id": x["id"], "foto": x.get("tiny_image", "")})
    return {"l": v}
if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip()[:80]
    if not q: print(__doc__); sys.exit(2)
    try: print(json.dumps(busca(q), ensure_ascii=False))
    except (OSError, ValueError): print(json.dumps({"error": "Sin internet no puedo averiguarlo"}, ensure_ascii=False)); sys.exit(1)
