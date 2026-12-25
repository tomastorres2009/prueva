#!/usr/bin/python3
"""Pone el dock de Onda encima de la barra de tareas de Plasma, sin tocar los archivos de Debian.

dock.py pon      arma la copia en /usr/local/share, que Plasma mira primero
dock.py revisa   despues de actualizar: rehace la copia si Plasma cambio
Si un dia Plasma cambia tanto que el parche no calza, la copia se quita y vuelve la barra normal: mejor sin adorno que sin barra.
"""
import hashlib, os, shutil, sys
DE = "/usr/share/plasma/plasmoids/org.kde.plasma.taskmanager"
A = "/usr/local/share/plasma/plasmoids/org.kde.plasma.taskmanager"
MIO = "/usr/share/onda/dock"

CAMBIOS = {
    "contents/ui/main.qml": [
        ("    property alias taskList: taskList\n", "    property alias taskList: taskList\n    property alias ondaDock: ondaDock\n"),
        ("        ToolTipDelegate {\n            id: openWindowToolTipDelegate\n", "        OndaDock { id: ondaDock; tareas: tasks; fila: taskList; lista: taskRepeater }\n\n        ToolTipDelegate {\n            id: openWindowToolTipDelegate\n"),
    ],
    "contents/ui/Task.qml": [
        ("    property bool completed: false\n", "    property bool completed: false\n    property alias ondaIcono: icon\n    readonly property bool ondaArranca: !inPopup && !!model.IsStartup\n    readonly property bool ondaTapa: !inPopup && !!tasksRoot.ondaDock && tasksRoot.ondaDock.tapa\n    property OndaSalto ondaSalto: OndaSalto { dock: task.tasksRoot.ondaDock; va: task.ondaArranca }\n"),
        ("        contextMenu = tasksRoot.createContextMenu(task, modelIndex(), args);\n", "        contextMenu = tasksRoot.createContextMenu(task, modelIndex(), args);\n        tasksRoot.ondaDock.menus += 1; contextMenu.Component.destruction.connect(() => { if (tasksRoot && tasksRoot.ondaDock) tasksRoot.ondaDock.menus -= 1 });\n"),
        ("        property bool isHovered: task.highlighted && Plasmoid.configuration.taskHoverEffect\n", "        property bool isHovered: task.highlighted && Plasmoid.configuration.taskHoverEffect && !(task.ondaTapa && tasksRoot.ondaDock.fuerza > 0)\n"),
        ("        id: frame\n", "        id: frame\n        transform: Matrix4x4 { matrix: task.ondaTapa ? tasksRoot.ondaDock.lleva(task.index, frame.width) : Qt.matrix4x4() }\n"),
        # El nombre de las apps cerradas lo dibuja el dock; el globo de Plasma queda para las ventanas abiertas.
        ("    active: !inPopup && !tasksRoot.groupDialog &&", "    active: !inPopup && !(tasksRoot.ondaDock && tasksRoot.ondaDock.cuanto > 0 && !model.IsWindow) && !tasksRoot.groupDialog &&"),
        ("        id: iconBox\n", "        id: iconBox\n        opacity: task.ondaTapa ? 0 : 1\n"),
    ],
    "contents/config/main.xml": [
        ('    <entry name="reverseMode" type="Bool">\n', ''.join(f'    <entry name="{n}" type="{t}">\n      <label>Onda</label>\n      <default>{d}</default>\n    </entry>\n' for n, t, d in (("ondaCrece", "Bool", "true"), ("ondaCuanto", "Int", "70"), ("ondaRebota", "Bool", "true"))) + '    <entry name="reverseMode" type="Bool">\n'),
    ],
}


def huella():
    h = hashlib.sha256()
    for b in (DE, MIO):
        for d, _, fs in sorted(os.walk(b)):
            for f in sorted(fs):
                with open(os.path.join(d, f), "rb") as x: h.update(f.encode() + x.read())
    with open(__file__, "rb") as x: h.update(x.read())
    return h.hexdigest()


def pon():
    t = A + ".nuevo"; shutil.rmtree(t, ignore_errors=True); os.makedirs(os.path.dirname(A), exist_ok=True); shutil.copytree(DE, t)
    for f, l in CAMBIOS.items():
        with open(f"{t}/{f}", encoding="utf-8") as x: s = x.read()
        for a, b in l:
            if s.count(a) != 1: shutil.rmtree(t); raise SystemExit(f"dock: {f} cambio y el parche no calza: {a.strip()[:60]}")
            s = s.replace(a, b)
        with open(f"{t}/{f}", "w", encoding="utf-8") as x: x.write(s)
    for f in ("OndaDock.qml", "OndaSalto.qml"): shutil.copy(f"{MIO}/{f}", f"{t}/contents/ui/{f}")
    with open(f"{t}/onda", "w") as x: x.write(huella())
    shutil.rmtree(A, ignore_errors=True); os.rename(t, A)


def main(a):
    if a == ["pon"]: pon(); return 0
    if a != ["revisa"]: return 2
    try:
        with open(f"{A}/onda") as x: igual = x.read() == huella()
    except OSError: igual = False
    if igual or not os.path.isdir(DE): return 0
    try: pon()
    except (SystemExit, OSError) as e: shutil.rmtree(A, ignore_errors=True); print(e, file=sys.stderr)
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
