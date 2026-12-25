#!/usr/bin/python3 -I
"""Grabadora de voz. Las grabaciones quedan en Documentos/Grabaciones y lo dicho se escribe dentro de la PC.

grabadora.py lista | graba micro|pc | texto ID | nombra ID NOMBRE | borra ID
graba: un renglon por nivel (0 a 1) hasta recibir SIGTERM; al final {"listo": ID}
"""
import array, json, os, re, signal, subprocess, sys, time
sys.dont_write_bytecode = True
class Mal(Exception): pass
try: DOC = subprocess.run(["xdg-user-dir", "DOCUMENTS"], capture_output=True, text=True, timeout=5).stdout.strip()
except (OSError, subprocess.TimeoutExpired): DOC = ""
D = os.path.join(DOC or os.path.expanduser("~"), "Grabaciones"); os.makedirs(D, exist_ok=True)
def dice(o): print(json.dumps(o, ensure_ascii=False), flush=True)
def ruta(n):
    if "/" in n or n.startswith(".") or not n.endswith(".ogg") or not os.path.isfile(f"{D}/{n}"): raise Mal("Esa grabación ya no está")
    return f"{D}/{n}"
def dura(f):
    try: return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, timeout=10).stdout.strip() or 0), 1)
    except (OSError, ValueError, subprocess.TimeoutExpired): return 0
def escrito(f):
    try:
        with open(f[:-4] + ".txt", encoding="utf-8") as x: return [{"s": int(m[1]) * 60 + int(m[2]), "t": m[3]} for m in re.finditer(r"^\[(\d+):(\d\d)\] (.*)$", x.read(500000), re.M)]
    except OSError: return None
def lista():
    v = [n for n in os.listdir(D) if n.endswith(".ogg") and not n.startswith(".")]; v.sort(key=lambda n: -os.path.getmtime(f"{D}/{n}"))
    return {"carpeta": D, "l": [{"id": n, "nombre": n[:-4], "en": os.path.getmtime(f"{D}/{n}"), "dura": dura(f"{D}/{n}"), "ruta": f"{D}/{n}", "texto": escrito(f"{D}/{n}")} for n in v[:200]]}
def graba(de):
    b = time.strftime("Grabación %Y-%m-%d %H.%M.%S"); f = f"{D}/{b}.ogg"; t = f"{D}/.{b}.ogg"; sigue = [True]
    signal.signal(signal.SIGTERM, lambda *_: sigue.__setitem__(0, False)); signal.signal(signal.SIGINT, signal.SIG_IGN)
    p = subprocess.Popen(["parec", "--format=s16le", "--rate=48000", "--channels=1", "--latency-msec=40", "--client-name=Grabadora", "-d", "@DEFAULT_MONITOR@" if de == "pc" else "@DEFAULT_SOURCE@"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "libopus", "-b:a", "48k", "-f", "ogg", "-y", t], stdin=subprocess.PIPE, start_new_session=True); n = 0
    try:
        while sigue[0]:
            d = os.read(p.stdout.fileno(), 4800)
            if not d: break
            e.stdin.write(d); n += len(d); a = array.array("h", d[:len(d) // 2 * 2])
            print(f"{min(1, (sum(x * x for x in a[::4]) / max(1, len(a[::4]))) ** .5 / 32768 * 7):.3f}", flush=True)
    except (BrokenPipeError, OSError): pass
    p.kill(); p.wait()
    try: e.stdin.close()
    except OSError: pass
    if e.wait(20) or n < 48000: 
        os.path.exists(t) and os.unlink(t); dice({"error": "No me llegó sonido. Revisa el micrófono" if n < 48000 else "No pude guardar la grabación"}); return
    os.rename(t, f); dice({"listo": os.path.basename(f)})
def texto(n):
    f = ruta(n); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki")); import voz
    if not voz.hay(): raise Mal("La voz de Esparki no está instalada en esta PC")
    fin = max(.1, dura(f)); o = voz.Oido(); v = o.detector(0.6, 20); l = []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-f", "s16le", "-ar", str(voz.RITMO), "-ac", "1", "-"], stdout=subprocess.PIPE)
    def saca():
        while not v.empty():
            s = v.front.start / voz.RITMO; m = list(v.front.samples); v.pop(); t = o.texto(m)
            if t: l.append((s, t)); dice({"s": round(s), "t": t, "va": round(min(1, s / fin), 3)})
    while d := p.stdout.read(1024): v.accept_waveform([x / 32768 for x in array.array("h", d[:len(d) // 2 * 2])]); saca()
    v.flush(); saca(); p.wait()
    with open(f[:-4] + ".txt.n", "w", encoding="utf-8") as x: x.writelines(f"[{int(s) // 60}:{int(s) % 60:02}] {t}\n" for s, t in l)
    os.replace(f[:-4] + ".txt.n", f[:-4] + ".txt"); dice({"fin": len(l)})
def nombra(n, a):
    f = ruta(n); a = re.sub(r"[/\x00-\x1f]", " ", a).strip(" .")[:100]
    if not a: raise Mal("Ponle un nombre")
    if os.path.exists(f"{D}/{a}.ogg") and a + ".ogg" != n: raise Mal("Ya hay una grabación con ese nombre")
    os.path.exists(f[:-4] + ".txt") and os.rename(f[:-4] + ".txt", f"{D}/{a}.txt"); os.rename(f, f"{D}/{a}.ogg"); return {"id": a + ".ogg"}
def borra(n):
    f = ruta(n)
    if subprocess.run(["gio", "trash", *[x for x in (f, f[:-4] + ".txt") if os.path.exists(x)]], stderr=subprocess.DEVNULL).returncode: raise Mal("No pude mandarla a la papelera")
    return {"si": True}
def main(a):
    if a == ["lista"]: return lista()
    if len(a) == 2 and a[0] == "graba" and a[1] in ("micro", "pc"): return graba(a[1])
    if len(a) == 2 and a[0] == "texto": return texto(a[1])
    if len(a) == 2 and a[0] == "borra": return borra(a[1])
    if len(a) == 3 and a[0] == "nombra": return nombra(a[1], a[2])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: r = main(sys.argv[1:]); r is None or dice(r)
    except Mal as e: dice({"error": str(e)}); sys.exit(1)
