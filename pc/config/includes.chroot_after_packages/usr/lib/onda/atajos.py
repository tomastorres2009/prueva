#!/usr/bin/python3 -I
"""Los atajos que uno trae de Windows. Los de programas estan en /usr/share/kglobalaccel; aqui, los que ya tienen dueño en KDE y hay que mudar.

atajos.py sesion                    al entrar, una sola vez por persona: solo cambia lo que siga como venia de fabrica
atajos.py otra N                    abre otra ventana de la app fijada en el lugar N de la barra (Windows + Shift + N)
atajos.py teclado | filtro | video  teclado en pantalla | filtro de color, para daltonismo | la pantalla se trabo: vuelve a empezar la barra y los efectos
atajos.py escritorio nuevo|cierra   otro escritorio y quedarse en el, o cerrar este (sus ventanas pasan al de al lado)
"""
import os, sys, time
S, C, A, M = 0x02000000, 0x04000000, 0x08000000, 0x10000000
TAB, ESC, IMPR, INICIO, ARRIBA, ABAJO = 0x01000001, 0x01000000, 0x01000009, 0x01000010, 0x01000013, 0x01000015
HECHO = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "onda", "atajos"); VERSION = "4"     # 2: las capturas pasan de Spectacle a la de Onda. 3: la lista entera de Windows 11. 4: la tecla de dormir
# (parte, accion): teclas que pierde, teclas que gana
MUDA = {
    ("kwin", "Window Maximize"): ((), (M | ARRIBA,)), ("kwin", "Window Quick Tile Top"): ((M | ARRIBA,), ()), ("kwin", "Window Minimize"): ((), (M | ABAJO,)), ("kwin", "Window Quick Tile Bottom"): ((M | ABAJO,), ()),
    ("kwin", "Overview"): ((M | ord("W"),), (M | TAB, C | A | TAB)), ("kwin", "Show Desktop"): ((M | ord("M"),), (M | ord("W"), M | ord(","))), ("kwin", "Edit Tiles"): ((M | ord("T"),), ()),
    ("org.kde.krunner.desktop", "_launch"): ((A | 0x20,), ()), ("kwin", "Window Operations Menu"): ((), (A | 0x20,)), ("kwin", "Window Maximize Vertical"): ((), (M | S | ARRIBA,)), ("plasmashell", "activate application launcher"): ((), (C | ESC,)),
    ("kwin", "Ventana con una mano"): ((M | ord("Z"),), (M | S | ord("Z"),)), ("kwin", "Elegir división"): ((), (M | ord("Z"),)), ("kwin", "Minimizar todo"): ((), (M | ord("M"),)), ("kwin", "Traer lo minimizado"): ((), (M | S | ord("M"),)), ("kwin", "Dejar solo esta ventana"): ((), (M | INICIO,)), ("kwin", "Mandar al fondo"): ((), (A | ESC,)),
    ("plasmashell", "stop current activity"): ((M | ord("S"),), ()), ("plasmashell", "manage activities"): ((M | ord("Q"),), ()), ("plasmashell", "next activity"): ((M | ord("A"), M | TAB), ()), ("plasmashell", "previous activity"): ((M | S | ord("A"), M | S | TAB), ()),
    ("org_kde_powerdevil", "Sleep"): ((0x01020004,), ()),
    ("org.kde.spectacle.desktop", "_launch"): ((IMPR, M | S | ord("S")), ()), ("org.kde.spectacle.desktop", "FullScreenScreenShot"): ((S | IMPR,), ()), ("org.kde.spectacle.desktop", "ActiveWindowScreenShot"): ((M | IMPR,), ()),
    ("org.kde.spectacle.desktop", "RecordRegion"): ((M | ord("R"), M | S | ord("R")), ()), ("org.kde.spectacle.desktop", "RecordScreen"): ((M | A | ord("R"),), ()),
}
# lo de Onda que pudo quedarse sin su tecla porque otro la tenia primero
NUESTRO = {"onda-dormir-atajo": (0x01020004,), "onda-captura-atajo": (IMPR, M | S | ord("S")), "onda-captura-toda-atajo": (M | IMPR, S | IMPR, C | IMPR), "onda-captura-ventana-atajo": (A | IMPR, M | A | IMPR), "onda-graba-atajo": (M | A | ord("R"),), "onda-buscar-atajo": (M | ord("S"), M | ord("Q"), M | ord("R")), "onda-resume-atajo": (M | S | ord("R"),), "onda-archivos-atajo": (M | ord("E"),), "onda-tareas-atajo": (C | S | 0x01000000, M | 0x01000000), "onda-dicta-atajo": (M | ord("H"), M | S | ord("H"))}
WIDGETS = {"org.onda.estado": "Meta+A", "org.onda.hora": "Meta+N"}


def sesion():
    try:
        with open(HECHO) as f:
            if f.read().strip() == VERSION: return
    except OSError: pass
    import dbus
    b = dbus.SessionBus()
    for _ in range(40):   # al entrar, cada parte del escritorio anota sus atajos cuando le toca
        if b.name_has_owner("org.kde.plasmashell") and b.name_has_owner("org.kde.kglobalaccel"): break
        time.sleep(1)
    time.sleep(6); k = b.get_object("org.kde.kglobalaccel", "/kglobalaccel"); K = "org.kde.KGlobalAccel"; hay = {}
    for c in k.allComponents(dbus_interface=K):
        for x in b.get_object("org.kde.kglobalaccel", c).allShortcutInfos(dbus_interface="org.kde.kglobalaccel.Component"): hay[str(x[2]), str(x[0])] = (str(x[3]), str(x[1]), [int(n) for n in x[6] if int(n)], [int(n) for n in x[7] if int(n)])
    def pon(q, teclas):
        p, n, _, _ = hay[q]; k.setForeignShortcutKeys(dbus.Array([q[0], q[1], p, n], signature="s"), dbus.Array([dbus.Struct([dbus.Array([t, 0, 0, 0], signature="i")], signature="ai") for t in teclas], signature="(ai)"), dbus_interface=K)
    for pierde in (True, False):   # primero se sueltan todas; despues se reparten
        for q, (menos, mas) in MUDA.items():
            if q not in hay or bool(menos) != pierde: continue
            _, _, tiene, fabrica = hay[q]
            if set(tiene) - set(fabrica) - set(mas) - set(menos): continue   # la persona ya lo cambio: se respeta
            quiere = [t for t in tiene if t not in menos] + [t for t in mas if t not in tiene]
            if quiere != tiene: pon(q, quiere)
    for d, teclas in NUESTRO.items():
        q = (d + ".desktop", "_launch")
        if q in hay and not set(teclas) <= set(hay[q][2]) and not set(hay[q][2]) - set(teclas): pon(q, list(teclas))
    guion = "var w = %s; panels().forEach(p => p.widgets().forEach(x => { if (w[x.type] && !x.globalShortcut) x.globalShortcut = w[x.type] }))" % __import__("json").dumps(WIDGETS)
    b.get_object("org.kde.plasmashell", "/PlasmaShell").evaluateScript(guion, dbus_interface="org.kde.PlasmaShell")
    os.makedirs(os.path.dirname(HECHO), exist_ok=True)
    with open(HECHO, "w") as f: f.write(VERSION + "\n")
def escritorio(que):
    import dbus
    o = dbus.SessionBus().get_object("org.kde.KWin", "/VirtualDesktopManager"); I = "org.kde.KWin.VirtualDesktopManager"; P = "org.freedesktop.DBus.Properties"
    todos = sorted((int(p), str(i)) for p, i, _ in o.Get(I, "desktops", dbus_interface=P)); este = str(o.Get(I, "current", dbus_interface=P))
    if que == "nuevo":
        if len(todos) >= 9: return
        o.createDesktop(dbus.UInt32(len(todos)), f"Escritorio {len(todos) + 1}", dbus_interface=I); time.sleep(.15)
        o.Set(I, "current", max((int(p), str(i)) for p, i, _ in o.Get(I, "desktops", dbus_interface=P))[1], dbus_interface=P)
    elif len(todos) > 1: o.removeDesktop(este, dbus_interface=I)


def corre(*o):
    import subprocess
    return subprocess.run(o, capture_output=True, text=True, timeout=40).stdout.strip()
def otra(n):
    import re, subprocess
    l = corre("gdbus", "call", "--session", "-d", "org.kde.plasmashell", "-o", "/PlasmaShell", "-m", "org.kde.PlasmaShell.evaluateScript", "panels().forEach(p => p.widgets('org.kde.plasma.icontasks').forEach(t => { t.currentConfigGroup = ['General']; print(String(t.readConfig('launchers', ''))) }))")
    v = re.findall(r"applications:([\w.+-]+?)\.desktop", l)
    if 0 < n <= len(v): subprocess.Popen(["kstart", "--application", v[n - 1]], start_new_session=True)
def efecto(n):
    r = corre("qdbus6", "org.kde.KWin", "/Effects", "org.kde.kwin.Effects.isEffectLoaded", n) == "true"
    corre("qdbus6", "org.kde.KWin", "/Effects", "org.kde.kwin.Effects." + ("unloadEffect" if r else "loadEffect"), n)
    if not r: corre("qdbus6", "org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure"); corre("qdbus6", "org.kde.KWin", "/Effects", "org.kde.kwin.Effects.reconfigureEffect", n)      # KWin lee el modo que tenia guardado hasta que se le avisa


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["sesion"]: sesion()
    elif len(a) == 2 and a[0] == "otra" and a[1].isdigit(): otra(int(a[1]))
    elif a == ["teclado"]: corre("qdbus6", "org.kde.KWin", "/VirtualKeyboard", "org.kde.kwin.VirtualKeyboard.forceActivate") if corre("qdbus6", "org.kde.KWin", "/VirtualKeyboard", "org.kde.kwin.VirtualKeyboard.available") == "true" else corre("gdbus", "call", "--session", "-d", "org.kde.kglobalaccel", "-o", "/component/onda_acceso_atajo_desktop", "-m", "org.kde.kglobalaccel.Component.invokeShortcut", "_launch")
    elif a == ["buscar"]:       # el boton no se puede tocar desde aqui: se le cambia un numero y el solo se abre
        import dbus
        dbus.SessionBus().get_object("org.kde.plasmashell", "/PlasmaShell").evaluateScript("var w = null; panels().forEach(p => { if (!w) w = p.widgets('org.onda.cajon')[0] }); if (w) { w.currentConfigGroup = ['General']; w.writeConfig('pide', %d); w.reloadConfig() }" % (int(time.time() * 10) % 1000000000 + 1), dbus_interface="org.kde.PlasmaShell")
    elif a == ["filtro"]: efecto("colorblindnesscorrection")
    elif a == ["video"]: corre("systemctl", "--user", "restart", "plasma-plasmashell"); corre("qdbus6", "org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure")
    elif a in (["escritorio", "nuevo"], ["escritorio", "cierra"]): escritorio(a[1])
    else: sys.exit(__doc__)
