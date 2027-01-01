#!/usr/bin/python3
"""Pone el dock y la bandeja de Onda encima de los de Plasma, sin tocar los archivos de Debian.

dock.py pon      arma las copias en /usr/local/share, que Plasma mira primero
dock.py revisa   despues de actualizar: rehace las copias si Plasma cambio
Si un dia Plasma cambia tanto que el parche no calza, la copia se quita y vuelve la barra normal: mejor sin adorno que sin barra.
"""
import hashlib, os, shutil, sys
DE = "/usr/share/plasma/plasmoids"
A = "/usr/local/share/plasma/plasmoids"
MIO = "/usr/share/onda"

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

# La bandeja, como en Windows: en la barra solo lo que esta pasando (el microfono, algo que pide atencion y lo que la persona fije);
# las apps que siguen abiertas por detras van al cuadrito de la flecha, solo con su icono. Lo que ya esta en el centro de control no se repite.
BANDEJA = {
    "contents/ui/main.qml": [
        ("""            return value === PlasmaCore.Types.ActiveStatus;
        }
        Component.onCompleted: sourceModel = Plasmoid.systemTrayModel // avoid unnecessary binding, it causes loops
""", """            return value === PlasmaCore.Types.ActiveStatus && !root.ondaGuarda(sourceModel, sourceRow, sourceParent, filterRole);
        }
        Component.onCompleted: sourceModel = Plasmoid.systemTrayModel // avoid unnecessary binding, it causes loops
"""),
        ("    readonly property alias hiddenModel: hiddenModel\n", """    readonly property alias hiddenModel: hiddenModel
    readonly property alias ondaModel: ondaModel
    // Los datos van seguidos en el modelo de Plasma: tipo, id, dibujable, clase, estado, estado efectivo (filterRole)
    function ondaApp(m, f, p, rol) { return m.data(m.index(f, 0, p), rol - 5) === "StatusNotifier" && !/videobridge/i.test(String(m.data(m.index(f, 0, p), rol - 4))) }
    function ondaGuarda(m, f, p, rol) {
        const i = m.index(f, 0, p), id = String(m.data(i, rol - 4)), estado = m.data(i, rol - 1)
        if (m.data(i, rol - 5) !== "StatusNotifier") return /keyboardlayout/.test(id)      // el idioma lo muestra Onda, al lado del wifi
        return !/microphone/i.test(id) && Plasmoid.configuration.shownItems.indexOf(id) < 0 && estado !== PlasmaCore.Types.NeedsAttentionStatus && estado !== PlasmaCore.Types.RequiresAttentionStatus
    }
    KItemModels.KSortFilterProxyModel {
        id: ondaModel
        filterRoleName: "effectiveStatus"
        filterRowCallback: (f, p) => { const v = sourceModel.data(sourceModel.index(f, 0, p), filterRole); return root.ondaApp(sourceModel, f, p, filterRole) && (v === PlasmaCore.Types.PassiveStatus || v === PlasmaCore.Types.ActiveStatus && root.ondaGuarda(sourceModel, f, p, filterRole)) }
        Component.onCompleted: sourceModel = Plasmoid.systemTrayModel
    }
"""),
        ("autoSize ? 1 : Math.max(1, Math.min(count, Math.floor(gridThickness / (smallIconSize + Kirigami.Units.smallSpacing))))", "1   // una sola fila, aunque la barra sea alta"),
    ],
    "contents/ui/ExpandedRepresentation.qml": [
        ("""    Layout.minimumWidth: Kirigami.Units.gridUnit * 24
    Layout.minimumHeight: Kirigami.Units.gridUnit * 24
""", """    readonly property bool chico: !systemTrayState.activeApplet
    Layout.minimumWidth: chico ? hiddenItemsView.layout.width : Kirigami.Units.gridUnit * 24
    Layout.minimumHeight: chico ? hiddenItemsView.layout.height : Kirigami.Units.gridUnit * 24
    Layout.preferredWidth: Layout.minimumWidth; Layout.preferredHeight: Layout.minimumHeight
    Layout.maximumWidth: chico ? Layout.minimumWidth : Kirigami.Units.gridUnit * 40; Layout.maximumHeight: chico ? Layout.minimumHeight : Kirigami.Units.gridUnit * 40
"""),
        ("        id: plasmoidHeading\n", "        id: plasmoidHeading\n        visible: !popup.chico\n"),
        ("            id: trayHeading\n", "            id: trayHeading\n            visible: !popup.chico\n"),
        ("            Layout.topMargin: Kirigami.Units.smallSpacing\n            visible: !systemTrayState.activeApplet\n", "            visible: !systemTrayState.activeApplet\n"),
    ],
    "contents/ui/items/AbstractItem.qml": [
        ("abstractItem.inVisibleLayout ? root.itemSize : Kirigami.Units.iconSizes.medium", "root.itemSize"),
        ("            visible: abstractItem.inHiddenLayout\n", "            visible: false\n"),
    ],
    # Con el cuadrito abierto, el globo de «cerrar» solo tapaba los iconos
    "contents/ui/ExpanderArrow.qml": [
        ("""    subText: systemTrayState.expanded ? i18n("Close popup") : i18n("Show hidden icons")
""", """    active: !systemTrayState.expanded
    subText: systemTrayState.expanded ? "" : "Mostrar íconos ocultos"
"""),
    ],
}
PIEZAS = (("org.kde.plasma.taskmanager", CAMBIOS, "dock", ("OndaDock.qml", "OndaSalto.qml")), ("org.kde.plasma.private.systemtray", BANDEJA, "bandeja", ("HiddenItemsView.qml",)))


def huella(de, mio):
    h = hashlib.sha256()
    for b in (f"{DE}/{de}", f"{MIO}/{mio}"):
        for d, _, fs in sorted(os.walk(b)):
            for f in sorted(fs):
                with open(os.path.join(d, f), "rb") as x: h.update(f.encode() + x.read())
    with open(__file__, "rb") as x: h.update(x.read())
    return h.hexdigest()


def pon(de, cambios, mio, mios):
    a = f"{A}/{de}"; t = a + ".nuevo"; shutil.rmtree(t, ignore_errors=True); os.makedirs(A, exist_ok=True); shutil.copytree(f"{DE}/{de}", t)
    for f, l in cambios.items():
        with open(f"{t}/{f}", encoding="utf-8") as x: s = x.read()
        for v, n in l:
            if s.count(v) != 1: shutil.rmtree(t); raise SystemExit(f"{mio}: {f} cambio y el parche no calza: {v.strip()[:60]}")
            s = s.replace(v, n)
        with open(f"{t}/{f}", "w", encoding="utf-8") as x: x.write(s)
    for f in mios: shutil.copy(f"{MIO}/{mio}/{f}", f"{t}/contents/ui/{f}")
    with open(f"{t}/onda", "w") as x: x.write(huella(de, mio))
    shutil.rmtree(a, ignore_errors=True); os.rename(t, a)


def main(a):
    if a == ["pon"]:
        for p in PIEZAS: pon(*p)
        return 0
    if a != ["revisa"]: return 2
    for p in PIEZAS:
        try:
            with open(f"{A}/{p[0]}/onda") as x: igual = x.read() == huella(p[0], p[2])
        except OSError: igual = False
        if igual or not os.path.isdir(f"{DE}/{p[0]}"): continue
        try: pon(*p)
        except (SystemExit, OSError) as e: shutil.rmtree(f"{A}/{p[0]}", ignore_errors=True); print(e, file=sys.stderr)
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
