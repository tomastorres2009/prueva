#!/usr/bin/python3 -I
"""El puntero de Onda, dibujado aca del color, forma y tamaño que quiera la persona, en el formato de Xcursor. Tambien la velocidad y los botones del raton.

puntero.py estado                 (JSON)
puntero.py pon CLAVE VALOR...     forma onda|clasica|punta, lleno #rrggbb|onda, borde #rrggbb, tam 24-128, agita si|no, esconde si|no, velocidad -1..1, pareja si|no, zurdo si|no, rueda 0.2-4, natural si|no, doble 150-900
puntero.py fabrica                como venia
puntero.py arma CARPETA           (al armar Onda) dibuja el que trae
Lo que no se dibuja lo pone Breeze."""
import glob, json, math, os, re, shutil, struct, subprocess, sys
try: import cairo
except ImportError: import cairocffi as cairo
TAM = (24, 30, 36, 48, 60, 72, 96, 128); NF = 24; ONDA = ((.29, .17, .38), (.11, .06, .16)); LLENO, BORDE, FORMA = ONDA, (1, 1, 1), "onda"
class Mal(Exception): pass
def lienzo(t): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, t, t); c = cairo.Context(s); c.scale(t / 32, t / 32); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c
def pinta(c, camino, grueso=1.5, relleno=True):
    c.save(); c.translate(.5, 1.0); camino(c); c.set_source_rgba(.08, .03, .12, .28); c.set_line_width(grueso + 2.2); c.stroke_preserve(); c.fill(); c.restore()
    camino(c); c.set_source_rgb(*BORDE); c.set_line_width(grueso * 2.1); c.stroke()
    camino(c)
    if relleno: g = cairo.LinearGradient(6, 3, 20, 28); g.add_color_stop_rgb(0, *LLENO[0]); g.add_color_stop_rgb(1, *LLENO[1]); c.set_source(g); c.fill()
def traza(c, camino, ancho=2.6):
    for col, w in (((.08, .03, .12, .25), ancho + 3.6), ((*BORDE, 1), ancho + 2.4), ((*[(x + y) / 2 for x, y in zip(*LLENO)], 1), ancho)): camino(c); c.set_source_rgba(*col); c.set_line_width(w); c.stroke()
def poli(*p):
    def f(c):
        c.new_path(); [c.line_to(*q) for q in p]; c.close_path()
    return f
FORMAS = {"onda": poli((5, 3.5), (5, 24), (10.2, 19.4), (13.6, 27), (17.4, 25.3), (14, 17.9), (20.8, 17.6)), "clasica": poli((5, 3.5), (5, 25.5), (9.9, 20.9), (13, 28), (15.9, 26.700), (12.900, 19.800), (19.500, 19.500)), "punta": poli((5, 3.5), (9.500, 25.500), (13.800, 16.800), (22.800, 13.200))}
def FLECHA(c): FORMAS[FORMA](c)
def mano(c):
    c.new_path(); c.move_to(11.2, 17); c.line_to(11.2, 6.2); c.curve_to(11.2, 3.4, 15.2, 3.4, 15.2, 6.2); c.line_to(15.2, 12.4); c.curve_to(15.8, 10.8, 18.8, 11, 18.9, 13); c.curve_to(19.6, 11.6, 22.4, 11.9, 22.5, 14); c.curve_to(23.4, 12.9, 25.8, 13.4, 25.8, 15.6); c.line_to(25.8, 20.5); c.curve_to(25.8, 26, 22.5, 28.5, 18, 28.5); c.curve_to(13.5, 28.5, 12, 26.5, 10, 23.4); c.line_to(6.6, 18.2); c.curve_to(5.4, 16.2, 8, 14.3, 9.6, 15.8); c.close_path()
def puno(c, a=False):
    y = 0 if a else 3; c.new_path(); c.move_to(8, 14 + y); c.curve_to(8, 9 + y, 11.4, 9 + y, 11.6, 11.4 + y); c.curve_to(11.8, 7.6 + y, 15.4, 7.6 + y, 15.6, 10.6 + y); c.curve_to(15.8, 7.4 + y, 19.4, 7.8 + y, 19.6, 11 + y); c.curve_to(20, 9 + y, 23.4, 9.4 + y, 23.4, 12.8 + y); c.line_to(23.4, 20); c.curve_to(23.4, 25.5, 20.5, 27.5, 16.5, 27.5); c.curve_to(12, 27.5, 10.4, 25.5, 8.6, 22.6); c.line_to(6.2, 18.8); c.curve_to(5, 17, 6.8, 15.4, 8, 16.4); c.close_path()
def texto(c): c.new_path(); c.move_to(12.5, 6); c.curve_to(15, 6, 16, 6.8, 16, 8); c.curve_to(16, 6.8, 17, 6, 19.5, 6); c.move_to(16, 8); c.line_to(16, 24); c.move_to(12.5, 26); c.curve_to(15, 26, 16, 25.2, 16, 24); c.curve_to(16, 25.2, 17, 26, 19.5, 26)
def doble(an):
    def f(c): c.new_path(); m = c.get_matrix(); c.translate(16, 16); c.rotate(an); [c.line_to(*q) for q in ((-12.5, 0), (-6.6, -5.4), (-6.6, -1.9), (6.6, -1.9), (6.6, -5.4), (12.5, 0), (6.6, 5.4), (6.6, 1.9), (-6.6, 1.9), (-6.6, 5.4))]; c.close_path(); c.set_matrix(m)
    return f
def cruz4(c):
    c.new_path(); m = c.get_matrix(); c.translate(16, 16)
    for i in range(4): [c.line_to(*q) for q in ((1.7, -1.7), (1.7, -7.4), (4.9, -7.4), (0, -12.8), (-4.9, -7.4), (-1.7, -7.4), (-1.7, -1.7))]; c.rotate(-math.pi / 2)
    c.close_path(); c.set_matrix(m)
def no(c): c.new_path(); c.arc(16, 16, 9.5, 0, 7); c.move_to(16 - 6.7, 16 - 6.7); c.line_to(16 + 6.7, 16 + 6.7)
def mira(c): c.new_path(); [(c.move_to(16 + a * 4, 16 + b * 4), c.line_to(16 + a * 11, 16 + b * 11)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
def aro(c, x, y, r, i, n):
    c.set_line_width(r * .42); c.new_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 1, 1, .92); c.set_line_width(r * .95); c.stroke(); c.new_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(.29, .17, .38, .25); c.set_line_width(r * .46); c.stroke()
    a = 2 * math.pi * i / n; c.new_path(); c.arc(x, y, r, a, a + 1.9); c.set_source_rgb(.886, .314, .227); c.stroke()
def ayuda(c, t): pinta(c, FLECHA); c.new_path(); c.arc(23, 9, 6.2, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); c.new_path(); c.arc(23, 9, 5, 0, 7); c.set_source_rgb(.886, .314, .227); c.fill(); c.set_source_rgb(1, 1, 1); c.set_line_width(1.5); c.new_path(); c.arc(23, 7.6, 1.8, math.pi, math.pi * 2.35); c.line_to(23, 10.2); c.stroke(); c.new_path(); c.arc(23, 12, .9, 0, 7); c.fill()
def con(marca):
    def f(c, t): pinta(c, FLECHA); marca(c)
    return f
def mas(c): c.new_path(); c.arc(23.5, 24, 5.6, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); c.new_path(); c.arc(23.5, 24, 4.6, 0, 7); c.set_source_rgb(.12, .54, .4); c.fill(); c.set_source_rgb(1, 1, 1); c.set_line_width(1.5); c.move_to(21, 24); c.line_to(26, 24); c.move_to(23.5, 21.5); c.line_to(23.5, 26.5); c.stroke()
def lado(an):
    def f(c, t): pinta(c, doble(an), 1.2)
    return f
P = {"left_ptr": (5, 3.5, lambda c, t: pinta(c, FLECHA)), "pointer": (13, 4, lambda c, t: pinta(c, mano)), "text": (16, 16, lambda c, t: traza(c, texto, 1.7)), "crosshair": (16, 16, lambda c, t: traza(c, mira, 1.8)), "move": (16, 16, lambda c, t: pinta(c, cruz4, 1.2)), "grab": (15, 14, lambda c, t: pinta(c, lambda z: puno(z, True))), "grabbing": (15, 16, lambda c, t: pinta(c, puno)),
     "not-allowed": (16, 16, lambda c, t: traza(c, no, 2.8)), "ns-resize": (16, 16, lado(math.pi / 2)), "ew-resize": (16, 16, lado(0)), "nwse-resize": (16, 16, lado(math.pi / 4)), "nesw-resize": (16, 16, lado(-math.pi / 4)), "help": (5, 3.5, ayuda), "copy": (5, 3.5, con(mas))}
AL = {"left_ptr": "default arrow top_left_arrow", "pointer": "hand hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106", "text": "xterm ibeam", "crosshair": "cross tcross cross_reverse", "move": "fleur size_all all-scroll 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f", "grab": "openhand 5aca4d189052212118709018842178c0 fcf21c00b30f7e3f83fe0dfd12e71cff", "grabbing": "closedhand dnd-move dnd-none 208530c400c041818281048008011002",
      "not-allowed": "forbidden no-drop dnd-no-drop circle crossed_circle 03b6e0fcb3499374a867c041f52298f0", "ns-resize": "size_ver sb_v_double_arrow v_double_arrow n-resize s-resize top_side bottom_side row-resize split_v 00008160000006810000408080010102 2870a09082c103050810ffdffffe0204", "ew-resize": "size_hor sb_h_double_arrow h_double_arrow e-resize w-resize left_side right_side col-resize split_h 028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230",
      "nwse-resize": "size_fdiag nw-resize se-resize top_left_corner bottom_right_corner c7088f0f3e6c8088236ef8e1e3e70000", "nesw-resize": "size_bdiag ne-resize sw-resize top_right_corner bottom_left_corner fcf1c3c7cd4491d801f1e1c78f100000", "help": "question_arrow whats_this left_ptr_help d9ce0ab605698f320427677b458ad60b 5c6cd98b3f3ebcb1f9c7f1c204630408", "copy": "dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8"}


def escribe(n, cuadros, D):
    im = b""; toc = []; pos = 16 + 12 * len(cuadros)
    for t, x, y, s, ms in cuadros: d = bytes(s.get_data()); ch = struct.pack("<9I", 36, 0xfffd0002, t, 1, t, t, x, y, ms) + d; toc.append(struct.pack("<3I", 0xfffd0002, t, pos)); im += ch; pos += len(ch)
    with open(f"{D}/{n}", "wb") as f: f.write(struct.pack("<4s3I", b"Xcur", 16, 0x10000, len(cuadros)) + b"".join(toc) + im)


def dibuja(D):
    """Todos los punteros a la carpeta del tema."""
    os.makedirs(D, exist_ok=True); al = dict(AL)
    for n, (hx, hy, f) in P.items():
        q = []
        for t in TAM: s, c = lienzo(t); f(c, t); s.flush(); q.append((t, int(hx * t / 32), int(hy * t / 32), s, 0))
        escribe(n, q, D)
    for n, chico in (("wait", False), ("progress", True)):
        q = []
        for t in TAM:
            for i in range(NF):
                s, c = lienzo(t)
                if chico: pinta(c, FLECHA); aro(c, 23.5, 22.5, 5, i, NF)
                else: aro(c, 16, 16, 9.5, i, NF)
                s.flush(); q.append((t, int((5 if chico else 16) * t / 32), int((3.5 if chico else 16) * t / 32), s, 34))
        escribe(n, q, D)
    al |= {"wait": "watch", "progress": "left_ptr_watch half-busy 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599 00000000000000020006000e7e9ffc3f"}
    for a, l in al.items():
        for b in l.split():
            if not os.path.lexists(f"{D}/{b}"): os.symlink(a, f"{D}/{b}")
    with open(D + "/../index.theme", "w") as f: f.write("[Icon Theme]\nName=Onda\nComment=Punteros de Onda\nInherits=breeze_cursors\n")


C = os.path.expanduser("~"); MIOS = C + "/.local/share/icons"; F = C + "/.config/onda/puntero.json"; NACE = {"forma": "onda", "lleno": "onda", "borde": "#ffffff", "tam": 24}
def corre(*o): return subprocess.run(o, capture_output=True, text=True, timeout=30).stdout.strip()
def lee():
    try:
        with open(F) as f: d = json.load(f); return {**NACE, **{k: d[k] for k in NACE if k in d}}
    except (OSError, ValueError): return dict(NACE)
def kde(f, g, k, d=""): return corre("kreadconfig6", "--file", f, *[x for y in g for x in ("--group", y)], "--key", k, "--default", d)
def ponkde(f, g, k, v): corre("kwriteconfig6", "--notify", "--file", f, *[x for y in g for x in ("--group", y)], "--key", k, v)
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def aplica(d):
    """Cada combinacion lleva su propio nombre: con el mismo, los programas abiertos seguirian mostrando el dibujo anterior."""
    global LLENO, BORDE, FORMA
    if (d["forma"], d["lleno"], d["borde"]) == ("onda", "onda", "#ffffff"): t = "Onda-puntero"
    else:
        LLENO = ONDA if d["lleno"] == "onda" else tuple(tuple(x + (1 - x) * k if k > 0 else x * (1 + k) for x in rgb(d["lleno"])) for k in (.14, -.14)); BORDE = rgb(d["borde"]); FORMA = d["forma"]
        t = f"Onda-mio-{d['forma']}-{d['lleno'].strip('#')}-{d['borde'].strip('#')}".lower().replace("onda-mio", "Onda-mio")
        if not os.path.exists(f"{MIOS}/{t}/index.theme"): dibuja(f"{MIOS}/{t}/cursors")
    corre("plasma-apply-cursortheme", t, "--size", str(d["tam"])); ponkde("kcminputrc", ["Mouse"], "cursorTheme", t); ponkde("kcminputrc", ["Mouse"], "cursorSize", str(d["tam"]))
    # Recien ahora, con todo escrito, se le avisa a la pantalla y a las apps abiertas (5: cambio el puntero). Antes el aviso salia primero, y el tamaño y el color nuevos se veian al reiniciar.
    corre("dbus-send", "--session", "--type=signal", "/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:5", "int32:0")
    corre("dbus-update-activation-environment", "--systemd", f"XCURSOR_THEME={t}", f"XCURSOR_SIZE={d['tam']}")
    for x in glob.glob(MIOS + "/Onda-mio-*"):
        if os.path.basename(x) != t: shutil.rmtree(x, ignore_errors=True)
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F + ".n", "w") as f: json.dump(d, f)
    os.replace(F + ".n", F)


def ratones():
    """Los ratones enchufados (el panel tactil tiene su propia pagina)."""
    try: import dbus; b = dbus.SessionBus(); I = "org.freedesktop.DBus.Properties"; K = "org.kde.KWin"; l = b.get_object(K, "/org/kde/KWin/InputDevice").Get("org.kde.KWin.InputDeviceManager", "devicesSysNames", dbus_interface=I)
    except Exception: return []
    v = []
    for n in l:
        try: p = b.get_object(K, f"/org/kde/KWin/InputDevice/{n}"); q = dbus.Interface(p, I); a = q.GetAll("org.kde.KWin.InputDevice")
        except dbus.DBusException: continue
        if a.get("pointer") and not a.get("touchpad") and not a.get("tabletTool"): v.append((q, a))
    return v


PROP = {"velocidad": "pointerAcceleration", "zurdo": "leftHanded", "rueda": "scrollFactor", "natural": "naturalScroll", "pareja": "pointerAccelerationProfileFlat"}
def estado():
    r = ratones(); a = r[0][1] if r else {}; tema = kde("kcminputrc", ["Mouse"], "cursorTheme", "Onda-puntero")
    try: tam = int(kde("kcminputrc", ["Mouse"], "cursorSize", "24"))
    except ValueError: tam = 24
    return {**lee(), "tam": tam, "propio": tema.startswith("Onda"), "agita": kde("kwinrc", ["Plugins"], "shakecursorEnabled", "true") == "true", "esconde": kde("kwinrc", ["Plugins"], "hidecursorEnabled", "false") == "true",
            "raton": str(a.get("name", "")), "plana": bool(a.get("supportsPointerAccelerationProfileFlat", False)), **{k: (float(a.get(p, 1)) if k in ("velocidad", "rueda") else bool(a.get(p, False))) for k, p in PROP.items()}, "doble": int(kde("kdeglobals", ["KDE"], "DoubleClickInterval", "400") or 400)}


def pon(k, v):
    si = v == "si"
    if k in NACE:
        d = lee(); d["tam"] = estado()["tam"]
        if k == "forma" and v not in FORMAS or k == "borde" and not re.fullmatch(r"#[0-9a-f]{6}", v.lower()) or k == "lleno" and v != "onda" and not re.fullmatch(r"#[0-9a-f]{6}", v.lower()): raise Mal("Eso no lo entiendo")
        d[k] = max(16, min(128, int(float(v)))) if k == "tam" else v.lower(); aplica(d)
    elif k in ("agita", "esconde"):
        n = {"agita": "shakecursor", "esconde": "hidecursor"}[k]; ponkde("kwinrc", ["Plugins"], n + "Enabled", "true" if si else "false")
        if k == "esconde": ponkde("kwinrc", ["Effect-hidecursor"], "HideOnTyping", "true"); ponkde("kwinrc", ["Effect-hidecursor"], "InactivityDuration", "0")
        corre("qdbus6", "org.kde.KWin", "/Effects", "org.kde.kwin.Effects." + ("loadEffect" if si else "unloadEffect"), n)
    elif k == "doble": ponkde("kdeglobals", ["KDE"], "DoubleClickInterval", str(max(150, min(900, int(float(v)))))); corre("dbus-send", "--session", "--type=signal", "/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:3", "int32:0")
    elif k in PROP:
        import dbus
        x = dbus.Double(max(-1, min(1, float(v)))) if k == "velocidad" else dbus.Double(max(.2, min(4, float(v)))) if k == "rueda" else dbus.Boolean(si)
        r = ratones()
        if not r: raise Mal("No veo un ratón conectado")
        for q, _ in r:
            q.Set("org.kde.KWin.InputDevice", PROP[k], x)
            if k == "pareja" and not si: q.Set("org.kde.KWin.InputDevice", "pointerAccelerationProfileAdaptive", dbus.Boolean(True))
    else: raise Mal("Eso no lo conozco")


def main(a):
    if a == ["estado"]: return estado()
    if len(a) == 2 and a[0] == "arma": dibuja(a[1] + "/usr/share/icons/Onda-puntero/cursors"); return {}
    if a == ["fabrica"]: aplica(dict(NACE)); return estado()
    if len(a) >= 3 and a[0] == "pon" and len(a) % 2:
        try: [pon(k, v) for k, v in zip(a[1::2], a[2::2])]
        except ValueError: raise Mal("Ese número no lo entiendo") from None
        return estado()
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
