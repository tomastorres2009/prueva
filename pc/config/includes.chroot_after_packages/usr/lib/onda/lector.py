#!/usr/bin/python3 -I
"""La voz de Esparki para leer y escribir en cualquier programa. lector.py lee [TEXTO] | dicta | calla | estado
«lee» y «dicta» son de prender y apagar: el mismo atajo los corta."""
import fcntl, json, os, re, signal, subprocess, sys, time
sys.dont_write_bytecode = True; YO = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [YO + "/esparki", YO]; RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"
def isla(t, x="", tipo="bien"): subprocess.run(["gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": tipo, "titulo": t, "texto": x}, ensure_ascii=False)], capture_output=True, timeout=5)
def quien(que):
    try:
        with open(f"{RUN}/onda-{que}.pid") as f: p = int(f.read())
        with open(f"/proc/{p}/cmdline", "rb") as f: return p if b"lector.py" in f.read() else None
    except (OSError, ValueError): return None
def corta(que):
    p = quien(que)
    if p: os.kill(p, signal.SIGTERM)
    return bool(p)
def empieza(que):
    with open(f"{RUN}/onda-{que}.pid", "w") as f: f.write(str(os.getpid()))
def pega(*o):
    try: return subprocess.run(["wl-paste", "--no-newline", *o], capture_output=True, timeout=4).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired): return ""
def lee(t):
    if corta("lee"): return {"calla": True}
    t = t or pega("--primary", "--type", "text") or pega("--type", "text"); t = re.sub(r"\s+", " ", t).strip()[:20000]
    if not t: isla("Marca un texto primero", "Y vuelve a apretar Windows + Mayús + L", "cuidado"); return {"error": "No hay texto marcado"}
    import voz
    if not voz.hay(): isla("La voz de Esparki no está instalada", "", "cuidado"); return {"error": "La voz no está instalada"}
    empieza("lee"); b = voz.Boca(); fin = lambda *_: (b.calla(), os._exit(0)); signal.signal(signal.SIGTERM, fin); isla("Leyendo", "Windows + Mayús + L lo para"); b.dice(t); return {"leyo": len(t)}
def esparki(met):
    from recado import Fallo, pide
    try: return pide("org.onda.Esparki", "/org/onda/Esparki", "org.onda.Esparki", met, espera=25)
    except Fallo: return None
def dicta():
    """El dictado vive en el servicio de Esparki, que ya tiene el oido cargado: por eso empieza al instante."""
    import voz
    if not voz.hay(): isla("La voz de Esparki no está instalada", "", "cuidado"); return {"error": "La voz no está instalada"}
    r = esparki("Dicta"); return {"error": "Esparki no contestó"} if r is None else {"dicta" if r else "para": True}
def dictando(): return json.loads(esparki("Estado") or "{}").get("fase") == "dicta"
def main(a):
    if a[:1] == ["lee"]: return lee(" ".join(a[1:]))
    if a == ["dicta"]: return dicta()
    if a == ["calla"]: return {"calla": corta("lee"), "para": dictando() and esparki("Dicta") is False}
    if a == ["estado"]: return {"lee": bool(quien("lee")), "dicta": dictando()}
    print(__doc__); sys.exit(2)
if __name__ == "__main__": r = main(sys.argv[1:]); print(json.dumps(r, ensure_ascii=False)); sys.exit(1 if "error" in r else 0)
