#!/usr/bin/python3 -I
"""Tus claves, guardadas en la billetera cifrada de la PC. Nunca se escriben en un archivo ni salen por internet.

claves.py lista | copia ID | copiausuario ID | pon (JSON por la entrada) | quita ID | inventa [LARGO] | filtradas | revisa (la clave por la entrada) | trae ARCHIVO.csv
Para saber si una clave se filtro se mandan solo 5 letras de su huella (Have I Been Pwned); la clave no se puede sacar de ahi.
"""
import csv, hashlib, json, os, re, secrets, string, subprocess, sys, time, urllib.request
import gi
gi.require_version("Secret", "1"); from gi.repository import GLib, Secret  # noqa: E402
ESQ = Secret.Schema.new("org.onda.Clave", Secret.SchemaFlags.NONE, {"id": Secret.SchemaAttributeType.STRING, "sitio": Secret.SchemaAttributeType.STRING, "usuario": Secret.SchemaAttributeType.STRING, "cambio": Secret.SchemaAttributeType.STRING})
class Mal(Exception): pass
def seguro(f, *a):
    try: return f(*a)
    except GLib.Error: raise Mal("Mientras pruebas Onda sin instalarla no se guardan claves. Ya instalada, se abre sola con tu contraseña" if os.path.isdir("/run/live/medium") else "La billetera de claves no abrió") from None
def todas(): return seguro(Secret.password_search_sync, ESQ, {}, Secret.SearchFlags.ALL | Secret.SearchFlags.UNLOCK, None)
def ficha(x): a = x.get_attributes(); return {"id": a.get("id", ""), "sitio": a.get("sitio", ""), "usuario": a.get("usuario", ""), "cambio": int(a.get("cambio") or 0)}
def lista(): return sorted((ficha(x) for x in todas()), key=lambda x: (x["sitio"].lower(), x["usuario"]))
def saca(i):
    c = seguro(Secret.password_lookup_sync, ESQ, {"id": i}, None)
    if c is None: raise Mal("Esa clave ya no está")
    return c
def al_portapapeles(t, secreto):
    # La marca hace que ningun historial la guarde; a los 40 segundos se vacia si nadie copio otra cosa
    if not secreto: subprocess.run(["wl-copy"], input=t.encode(), timeout=5); return
    yo = os.path.abspath(__file__); p = subprocess.Popen(["/usr/bin/python3", "-I", yo, "_presta"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True); p.stdin.write(t.encode()); p.stdin.close()
def presta():
    c = sys.stdin.buffer.read()
    try: p = subprocess.Popen(["wl-copy", "--sensitive", "--foreground"], stdin=subprocess.PIPE)
    except OSError: return
    p.stdin.write(c); p.stdin.close()
    try: p.wait(40)
    except subprocess.TimeoutExpired: p.terminate(); subprocess.run(["wl-copy", "--clear"], timeout=5)
def pon(d):
    s, u, c = (str(d.get(k) or "").strip() if k != "clave" else str(d.get(k) or "") for k in ("sitio", "usuario", "clave")); i = d.get("id") or secrets.token_hex(8)
    if not s: raise Mal("Falta de qué sitio es")
    if not c and d.get("id"): c = saca(i)
    if not c: raise Mal("Falta la clave")
    if d.get("id"): seguro(Secret.password_clear_sync, ESQ, {"id": i}, None)
    seguro(Secret.password_store_sync, ESQ, {"id": i, "sitio": s[:120], "usuario": u[:120], "cambio": str(int(time.time()))}, Secret.COLLECTION_DEFAULT, f"{s} ({u})" if u else s, c, None); return {"id": i}
def inventa(n=18):
    g = [string.ascii_lowercase.replace("l", ""), string.ascii_uppercase.replace("I", "").replace("O", ""), string.digits.replace("0", "").replace("1", ""), "-_.!#+*"]; n = max(8, min(64, n))
    while True:
        c = "".join(secrets.choice("".join(g)) for _ in range(n))
        if all(any(x in y for x in c) for y in g): return c
def veces(c):
    h = hashlib.sha1(c.encode()).hexdigest().upper()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.pwnedpasswords.com/range/" + h[:5], headers={"user-agent": "Onda", "add-padding": "true"}), timeout=15) as r: t = r.read().decode()
    except OSError: raise Mal("Sin internet no puedo revisarlas") from None
    m = re.search(rf"^{h[5:]}:(\d+)", t, re.M); return int(m[1]) if m else 0
def filtradas():
    v = []; mias = {}
    for x in todas():
        f = ficha(x); c = saca(f["id"]); mias.setdefault(c, []).append(f["id"]); n = veces(c); v.append({"id": f["id"], "veces": n, "corta": len(c) < 10})
    rep = {i for l in mias.values() if len(l) > 1 for i in l}; return [{**x, "repetida": x["id"] in rep} for x in v]
def trae(r):
    """El CSV que exportan Chrome, Edge, Firefox, Bitwarden y otros."""
    n = 0; ya = {(x["sitio"], x["usuario"]) for x in lista()}
    try:
        with open(r, encoding="utf-8-sig", newline="") as f:
            for d in csv.DictReader(f):
                d = {(k or "").lower().strip(): (v or "") if isinstance(v, str) else "" for k, v in d.items()}; u = next((d[k] for k in ("url", "login_uri", "web site", "website") if d.get(k)), "")
                s = re.sub(r"^(?:https?://)?(?:www\.)?", "", u).split("/")[0] or d.get("name") or d.get("title") or ""; q = next((d[k] for k in ("username", "login_username", "user name", "user", "login") if d.get(k)), ""); c = next((d[k] for k in ("password", "login_password") if d.get(k)), "")
                if s and c and (s, q) not in ya: pon({"sitio": s, "usuario": q, "clave": c}); ya.add((s, q)); n += 1
    except (OSError, UnicodeDecodeError, csv.Error): raise Mal("No pude leer ese archivo") from None
    if not n: raise Mal("Ese archivo no trae claves nuevas")
    return {"traidas": n}
def main(a):
    if a == ["_presta"]: presta(); return None
    if a == ["lista"]: return lista()
    if len(a) == 2 and a[0] == "copia": al_portapapeles(saca(a[1]), True); return {"si": True}
    if len(a) == 2 and a[0] == "copiausuario": al_portapapeles(next((x["usuario"] for x in lista() if x["id"] == a[1]), ""), False); return {"si": True}
    if a == ["pon"]: return pon(json.loads(sys.stdin.read(20000)))
    if len(a) == 2 and a[0] == "quita": seguro(Secret.password_clear_sync, ESQ, {"id": a[1]}, None); return {"si": True}
    if a[:1] == ["inventa"] and len(a) <= 2: return {"clave": inventa(int(a[1]) if len(a) == 2 and a[1].isdigit() else 18)}
    if a == ["filtradas"]: return filtradas()
    if a == ["revisa"]: return {"veces": veces(sys.stdin.read(2000).rstrip("\n"))}
    if len(a) == 2 and a[0] == "trae": return trae(a[1])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try:
        r = main(sys.argv[1:])
        if r is not None: print(json.dumps(r, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
