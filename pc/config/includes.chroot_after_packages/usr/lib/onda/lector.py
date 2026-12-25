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
def dicta():
    if corta("dicta"): return {"para": True}
    import voz
    if not voz.hay(): isla("La voz de Esparki no está instalada", "", "cuidado"); return {"error": "La voz no está instalada"}
    empieza("dicta"); fin = [False]; signal.signal(signal.SIGTERM, lambda *_: fin.__setitem__(0, True)); isla("Preparando el oído", "", "bien"); o = voz.Oido(); o.calienta(); isla("Habla, yo escribo", "Windows + Mayús + H lo para"); ult = [time.time()]; todo = ""
    PUNTOS = [(r"\s*\bpunto y aparte\b[.,]?", ".\n"), (r"\s*\bnuev[oa] (?:renglon|renglón|línea|linea)\b[.,]?", "\n"), (r"\s*\bpunto\b[.,]?(?=\s|$)", "."), (r"\s*\bcoma\b[.,]?(?=\s|$)", ","), (r"\s*\bdos puntos\b[.,]?", ":"), (r"\bsigno de pregunta\b[.,]?", "?")]
    for m in o.frases(lambda: fin[0] or time.time() - ult[0] > 45, silencio=0.8, tope=20):
        t = o.texto(m)
        if not t: continue
        ult[0] = time.time()
        for a, b in PUNTOS: t = re.sub(a, b, t, flags=re.I)
        t = t if t.endswith("\n") else t + " "; todo += t
        r = subprocess.run(["/usr/bin/python3", "-I", YO + "/esparki/manos.py", "escribe", t], capture_output=True, text=True, timeout=20)
        if r.returncode:
            subprocess.run(["wl-copy"], input=todo.strip().encode(), timeout=5); isla("Esa ventana no me deja escribir", "Lo dejé copiado: pégalo con Ctrl + V", "cuidado")
            if "claves" in r.stdout: break
    isla("Dejé de escuchar", "", "bien"); return {"texto": todo.strip()}
def main(a):
    if a[:1] == ["lee"]: return lee(" ".join(a[1:]))
    if a == ["dicta"]: return dicta()
    if a == ["calla"]: return {"calla": corta("lee"), "para": corta("dicta")}
    if a == ["estado"]: return {"lee": bool(quien("lee")), "dicta": bool(quien("dicta"))}
    print(__doc__); sys.exit(2)
if __name__ == "__main__": r = main(sys.argv[1:]); print(json.dumps(r, ensure_ascii=False)); sys.exit(1 if "error" in r else 0)
