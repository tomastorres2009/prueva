#!/usr/bin/python3 -I
"""Los subtitulos de un video, listos para mostrar, y la foto de un instante.

subtitulo.py VIDEO            busca al lado el .srt, .vtt o .ass que se llame igual (primero el que diga español)
subtitulo.py de ARCHIVO       lee ese archivo
subtitulo.py foto VIDEO SEG   guarda ese instante en Imágenes
Contesta {"l": [[empieza, termina, "texto"], ...]} en milisegundos y en orden.
"""
import html, json, os, re, subprocess, sys
TIPOS = (".srt", ".vtt", ".ass", ".ssa"); TOPE = 8 << 20
def texto(r):
    with open(r, "rb") as f: b = f.read(TOPE)
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"): return b.decode("utf-16", "replace")
    try: return b.decode("utf-8-sig")
    except UnicodeDecodeError: return b.decode("cp1252", "replace")      # los de antes venian asi
def ms(t):
    p = t.replace(",", ".").split(":"); s = 0.0
    for x in p: s = s * 60 + float(x)
    return round(s * 1000)
def limpia(t): return html.unescape(re.sub(r"<[^>]*>|\{\\[^}]*\}", "", t)).strip()
def lee(r):
    t = texto(r).replace("\r\n", "\n").replace("\r", "\n"); l = []
    if r.lower().endswith((".ass", ".ssa")):
        orden = None
        for x in t.split("\n"):
            if x.startswith("[") : orden = None
            elif x.startswith("Format:") : orden = [c.strip().lower() for c in x[7:].split(",")]
            elif x.startswith("Dialogue:") and orden and "text" in orden:
                c = x[9:].split(",", len(orden) - 1)
                if len(c) < len(orden): continue
                d = dict(zip(orden, c))
                if re.search(r"\\p[1-9]", d["text"]): continue          # dibujos, no palabras
                try: l.append([ms(d["start"].strip()), ms(d["end"].strip()), limpia(re.sub(r"\\[Nn]", "\n", d["text"]).replace("\\h", " "))])
                except (KeyError, ValueError): continue
    else:
        H = r"(\d{1,3}:\d{2}(?::\d{2})?[.,]\d{1,3})"
        for b in re.split(r"\n[ \t]*\n", t):
            m = re.search(H + r"\s*-->\s*" + H + r"[^\n]*\n?(.*)", b, re.S)
            if m: l.append([ms(m[1]), ms(m[2]), limpia(m[3])])
    return sorted(x for x in l if x[2] and x[1] > x[0])
def al_lado(v):
    d, n = os.path.split(os.path.abspath(v)); n = os.path.splitext(n)[0]; c = []
    for q in (d, *(os.path.join(d, x) for x in ("Subs", "subs", "Subtitles", "Subtitulos", "Subtítulos"))):
        try: c += [os.path.join(q, x) for x in os.listdir(q) if x.lower().endswith(TIPOS) and x.startswith(n) and not x[len(n):len(n) + 1].isalnum()]
        except OSError: pass
    def vale(r):
        s = os.path.splitext(os.path.basename(r))[0][len(n):].lower()
        return (0 if re.search(r"(^|[^a-z])(es|spa|esp|español|espanol|spanish|lat|latino|es-\w+)([^a-z]|$)", s) else 1 if not s else 2, r)
    return min(c, key=vale) if c else None
def foto(v, s):
    s = max(0.0, float(s)); d = subprocess.run(["xdg-user-dir", "PICTURES"], capture_output=True, text=True).stdout.strip() or os.path.expanduser("~/Imágenes")
    os.makedirs(d, exist_ok=True); b = os.path.join(d, f"{os.path.splitext(os.path.basename(v))[0][:80]} {int(s) // 60}-{int(s) % 60:02d}"); r = b + ".png"; i = 2
    while os.path.exists(r): r = f"{b} ({i}).png"; i += 1
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{s:.2f}", "-i", "file:" + os.path.abspath(v), "-frames:v", "1", "file:" + r], capture_output=True, timeout=40)
    return {"ruta": r} if p.returncode == 0 and os.path.isfile(r) else {"error": "No se pudo"}
def main(a):
    if len(a) == 3 and a[0] == "foto": return foto(a[1], a[2])
    if len(a) == 2 and a[0] == "de": return {"l": lee(a[1])}
    if len(a) == 1:
        r = al_lado(a[0]); return {"l": lee(r), "de": r} if r else {"l": []}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except (OSError, ValueError, subprocess.SubprocessError): print(json.dumps({"error": "No pude leerlo", "l": []}, ensure_ascii=False)); sys.exit(1)
