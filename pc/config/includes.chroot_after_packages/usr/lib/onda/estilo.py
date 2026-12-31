#!/usr/bin/python3 -I
"""Iconos, punteros, sonidos y letra por programa. estilo.py estado | iconos ID | puntero ID | sonidos ID | letra PROGRAMA FAMILIA|- | letras | programas   (JSON)"""
import glob, json, os, re, subprocess, sys
from xml.sax.saxutils import escape, unescape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import modos  # noqa: E402
C = os.path.expanduser("~"); F = C + "/.config/fontconfig/conf.d/60-onda-programas.conf"
class Mal(Exception): pass
def temas(que):
    v = {}
    for b in (C + "/.local/share", C, "/usr/local/share", "/usr/share"):
        for x in glob.glob(f"{b}/{'.' if b == C else ''}{'sounds' if que == 'sonidos' else 'icons'}/*/index.theme"):
            i = os.path.basename(os.path.dirname(x))
            try:
                with open(x, encoding="utf-8", errors="replace") as f: t = f.read(20000)
            except OSError: continue
            cur = os.path.isdir(os.path.dirname(x) + "/cursors")
            if i in v or re.search(r"^Hidden=true", t, re.M) or i.startswith("Onda-mio") or i in ("hicolor", "locolor", "default", "OndaClaro", "freedesktop", "Papirus-Dark", "Papirus-Light", "breeze-dark", "Adwaita") or que == "iconos" and (not re.search(r"^Directories=.+", t, re.M) or cur and "apps" not in t) or que == "punteros" and not cur: continue
            m = re.search(r"^Name(?:\[es\])?=(.+)$", t, re.M); v[i] = {"Onda-puntero": "Onda", "breeze_cursors": "Breeze", "Breeze_Light": "Breeze claro", "ocean": "Ocean, el de KDE", "oxygen": "Oxygen, clásico"}.get(i, m[1] if m else i)
    return [{"id": k, "dice": n} for k, n in sorted(v.items(), key=lambda z: (not z[0].startswith("Onda"), z[1].lower()))]
def claro(): return modos.lee("kdeglobals", "General", "ColorScheme", "Onda") == "OndaClaro"
def para(i, claro):
    b = {"Onda": ("Onda", "OndaClaro"), "Papirus": ("Papirus-Dark", "Papirus-Light"), "breeze": ("breeze-dark", "breeze")}.get(base(i)); return b[claro] if b else i
def pareja(i):
    """El mismo paquete, en su version para el modo de ahora."""
    return para(i, claro())
def base(i): return {"OndaClaro": "Onda", "Papirus-Dark": "Papirus", "Papirus-Light": "Papirus", "breeze-dark": "breeze"}.get(i, i)
def reglas():
    try:
        with open(F, encoding="utf-8") as f: t = f.read()
    except OSError: return {}
    return {unescape(a): unescape(b) for a, b in re.findall(r'name="prgname"[^>]*><string>([^<]+)</string></test><edit[^>]*><string>([^<]+)<', t)}
def letra(p, fam):
    r = reglas(); p = p.strip()
    if not re.fullmatch(r"[\w.+-]{1,60}", p): raise Mal("Ese programa no lo conozco")
    if fam == "-": r.pop(p, None)
    elif fam not in letras(): raise Mal("Esa letra no está instalada")
    else: r[p] = fam
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F, "w", encoding="utf-8") as f: f.write('<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<!-- Lo escribe Ajustes de Onda -->\n<fontconfig>\n' + "".join(f'<match target="pattern"><test name="prgname" compare="eq"><string>{escape(a)}</string></test><edit name="family" mode="prepend" binding="strong"><string>{escape(b)}</string></edit></match>\n' for a, b in r.items()) + "</fontconfig>\n")
def letras(): return sorted({x.split(",")[0].strip() for x in subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, timeout=20).stdout.splitlines() if x.strip()}, key=str.lower)
def programas():
    v = {}
    for b in (C + "/.local/share/applications", "/usr/local/share/applications", "/usr/share/applications"):
        for x in glob.glob(b + "/*.desktop"):
            with open(x, encoding="utf-8", errors="replace") as f: t = f.read(30000).split("\n[Desktop Action")[0]
            if re.search(r"^NoDisplay=true", t, re.M): continue
            n = re.search(r"^Name\[es\]=(.+)$", t, re.M) or re.search(r"^Name=(.+)$", t, re.M); e = re.search(r"^Exec=(?:env (?:\S+=\S+ )*)?\"?(\S+?)\"?(?: |$)", t, re.M)
            if n and e and (p := os.path.basename(e[1])) and p not in ("sh", "bash", "python3", "flatpak", "xdg-open") and not p.startswith("onda-"): v.setdefault({"google-chrome-stable": "chrome", "code": "code"}.get(p, p), n[1])
    return [{"id": k, "dice": n} for k, n in sorted(v.items(), key=lambda z: z[1].lower())]
def estado(): return {"iconos": base(modos.lee("kdeglobals", "Icons", "Theme", "Onda")), "puntero": modos.lee("kcminputrc", "Mouse", "cursorTheme", "Onda-puntero"), "sonidos": modos.lee("kdeglobals", "Sounds", "Theme", "Onda"), "temas": {k: temas(k) for k in ("iconos", "punteros", "sonidos")}, "reglas": [{"id": a, "letra": b} for a, b in reglas().items()]}
def main(a):
    if a == ["estado"]: return estado()
    if a == ["letras"]: return letras()
    if a == ["programas"]: return programas()
    if len(a) == 2 and a[0] in ("iconos", "puntero", "sonidos"):
        if a[1] not in [x["id"] for x in temas({"puntero": "punteros"}.get(a[0], a[0]))]: raise Mal("Ese paquete no está instalado")
        if a[0] == "iconos":
            modos.pon("kdeglobals", "Icons", "Theme", pareja(a[1]))
            for i in range(6): modos.corre("dbus-send", "--session", "--type=signal", "/KIconLoader", "org.kde.KIconLoader.iconChanged", f"int32:{i}")
        elif a[0] == "puntero": modos.corre("plasma-apply-cursortheme", a[1]); modos.pon("kcminputrc", "Mouse", "cursorTheme", a[1])
        else: modos.pon("kdeglobals", "Sounds", "Theme", a[1]); s = next(iter(glob.glob(f"/usr/share/sounds/{a[1]}/stereo/message-new-instant.og*")), ""); s and subprocess.Popen(["paplay", s])
        return estado()
    if len(a) == 3 and a[0] == "letra": letra(a[1], a[2]); return estado()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
