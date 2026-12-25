#!/usr/bin/python3 -I
"""Otras voces para Esparki. voces.py lista | baja ID | pon ID | quita ID | prueba ID      (se guardan en tu carpeta; la de fabrica es «onda»)"""
import hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request
D = os.path.expanduser("~/.local/share/onda/voces"); C = os.path.expanduser("~/.config/onda/voz")
V = {"onda": ("Clara", "Mujer, México", ""), "es_MX-ald-medium": ("Aldo", "Hombre, México", "c60cf7bc853eb01a875fba0756523fecf9d9f46c763b19785d223fc981fb4fb6"), "es_ES-davefx-medium": ("David", "Hombre, España", "a3f6beb54a9cb893279f72978a22f807a4d9fc9c7848157b524d5cc7b7f58b22"), "es_AR-daniela-high": ("Daniela", "Mujer, Argentina", "71cbf6b7f646ab74f3c51336151abef41e6c54467ac929ffdb19ed706a07dd7b")}
class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def esta(i): return i == "onda" or os.path.exists(f"{D}/{i}/tokens.txt")
def cual():
    try:
        with open(C) as f: i = f.read().strip()
    except OSError: return "onda"
    return i if i in V and esta(i) else "onda"
def baja(i):
    os.makedirs(D, exist_ok=True); h = hashlib.sha256(); va = 0; u = 0
    with tempfile.TemporaryDirectory(dir=D) as t:
        try:
            with urllib.request.urlopen(f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-{i}.tar.bz2", timeout=30) as r, open(t + "/v", "wb") as f:
                n = int(r.headers.get("content-length") or 1)
                while b := r.read(1 << 18):
                    f.write(b); h.update(b); va += len(b)
                    if time.time() - u > .4: u = time.time(); dice(va=va / n)
        except OSError: raise Mal("Se cortó el internet") from None
        if h.hexdigest() != V[i][2]: raise Mal("Lo que bajó no es lo que esperaba. No lo guardé")
        with tarfile.open(t + "/v") as z: z.extractall(t + "/x", filter="data")
        x = os.path.join(t, "x", os.listdir(t + "/x")[0]); shutil.rmtree(x + "/espeak-ng-data", True); os.path.isdir(f"{D}/{i}") or shutil.move(x, f"{D}/{i}")
def main(a):
    if a == ["lista"]: return dice(cual=cual(), l=[{"id": k, "nombre": v[0], "dice": v[1], "esta": esta(k)} for k, v in V.items()])
    if len(a) == 2 and a[1] in V:
        i = a[1]
        if a[0] == "baja": esta(i) or baja(i); a[0] = "pon"
        if a[0] == "pon":
            if not esta(i): raise Mal("Primero hay que bajarla")
            os.makedirs(os.path.dirname(C), exist_ok=True)
            with open(C, "w") as f: f.write(i)
            subprocess.run(["systemctl", "--user", "try-restart", "onda-esparki.service"], capture_output=True, timeout=20); return main(["lista"])
        if a[0] == "quita" and i != "onda":
            if cual() == i: os.unlink(C)
            shutil.rmtree(f"{D}/{i}", True); return main(["lista"])
        if a[0] == "prueba" and esta(i):
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/esparki"); os.environ["ONDA_VOZ"] = i; import voz
            voz.Boca().dice("Hola, soy Esparki. ¿En qué te ayudo?"); return dice(si=True)
    print(__doc__); return 2
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Mal as e: dice(error=str(e)); sys.exit(1)
