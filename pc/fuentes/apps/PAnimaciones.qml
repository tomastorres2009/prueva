import QtQuick
import QtQuick.Layouts
// Cuanto se mueve todo. Cada nivel es una mezcla de cosas que tambien se cambian por separado abajo.
Hoja { id: h
    property real vel: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)); property bool gota: String(sis.lee("kwinrc", "Plugins", "wobblywindowsEnabled", true)) === "true"
    property string abre: String(sis.lee("kwinrc", "Plugins", "magiclampEnabled", true)) === "true" ? "lampara" : String(sis.lee("kwinrc", "Plugins", "squashEnabled", false)) === "true" ? "encoge" : "nada"
    property bool rebota: true; property string nota: ""
    readonly property string nivel: vel === 0 ? "nada" : ventana.vidrio && gota && rebota ? "todo" : ventana.vidrio && !gota && !rebota ? "medio" : !ventana.vidrio && !gota && !rebota ? "poco" : ""
    readonly property string dock: "panels().forEach(function(p) { p.widgets('org.kde.plasma.icontasks').forEach(function(t) { t.currentConfigGroup = ['General']; "
    Component.onCompleted: sis.plasma(dock + "print(String(t.readConfig('ondaRebota', true))) }) })", t => rebota = String(t).trim() !== "false")
    function ponVel(v) { vel = v; ventana.quieto = v === 0; sis.pon("kdeglobals", "KDE", "AnimationDurationFactor", v); sis.senal("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", [3, 0]); sis.kwin() }
    function ponGota(si) { gota = si; sis.efecto("wobblywindows", si) }
    function ponRebota(si) { rebota = si; sis.plasma(dock + "t.writeConfig('ondaRebota', " + si + "); t.reloadConfig() }) })") }
    function ponAbre(q) { abre = q; sis.efecto("magiclamp", q === "lampara"); sis.efecto("squash", q === "encoge") }
    function pon(n) { nota = ""; vel = n === "nada" ? 0 : 1; gota = rebota = n === "todo"; abre = n === "todo" || n === "medio" ? "lampara" : n === "poco" ? "encoge" : "nada"; ventana.quieto = vel === 0; ventana.vidrio = n === "todo" || n === "medio"; sis.corre("/usr/bin/python3 -I /usr/lib/onda/animaciones.py pon " + n) }
    // Sin grafica de verdad, nada se mueve; con poca memoria o solo la integrada, a la mitad.
    function elige() { sis.corre("ls /dev/dri 2>/dev/null | grep -c renderD; awk '/MemTotal/ {print int($2/1048576+0.5)}' /proc/meminfo; ls /sys/class/drm 2>/dev/null | grep -cE '^card[0-9]+$'", t => { const l = t.split("\n").map(Number), n = !l[0] ? "nada" : l[1] < 6 ? "poco" : l[1] < 12 && l[2] < 2 ? "medio" : "todo"; pon(n); nota = "Para esta PC: " + ({ nada: "ninguna", poco: "ligeras", medio: "equilibradas", todo: "completas" })[n] }) }
    arriba: [ GridLayout { Layout.fillWidth: true; columns: width > 720 ? 4 : 2; columnSpacing: 12; rowSpacing: 12; uniformCellWidths: true
        Repeater { model: [["todo", "Completas", "Todo el vidrio y el movimiento", "estrella", "#d9432f", 0.95], ["medio", "Equilibradas", "Vidrio, con menos movimiento", "sol", "#c98414", 0.62], ["poco", "Ligeras", "Solo apariciones suaves", "hoja", "#4b8f2f", 0.28], ["nada", "Ninguna", "Todo al instante", "rayo", "#2f73c4", 0.06]]
            Rectangle { id: t; required property var modelData; readonly property bool es: h.nivel === modelData[0]; Layout.fillWidth: true; Layout.preferredHeight: 186; radius: 20; color: es ? "#40ffffff" : z.containsMouse ? "#2effffff" : "#1affffff"; border.width: es || activeFocus ? 2.5 : 1; border.color: es ? "#ff8a6b" : activeFocus ? "#fff" : "#38ffffff"; scale: z.pressed ? 0.97 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } Behavior on color { ColorAnimation { duration: 140 } }
                activeFocusOnTab: true; Keys.onReturnPressed: h.pon(modelData[0]); Keys.onSpacePressed: h.pon(modelData[0]); Accessible.role: Accessible.RadioButton; Accessible.name: modelData[1]; Accessible.description: modelData[2]; Accessible.checked: es; Accessible.onPressAction: h.pon(modelData[0])
                Loseta { x: 18; y: 18; glifo: t.modelData[3]; tono: t.modelData[4]; scale: 1.25 } Letra { x: 16; y: 62; width: parent.width - 32; text: t.modelData[1]; font.pixelSize: 17; font.weight: Font.DemiBold } Letra { x: 16; y: 88; width: parent.width - 32; text: t.modelData[2]; font.pixelSize: 13; wrapMode: Text.Wrap; maximumLineCount: 2 }
                Rectangle { x: 16; width: parent.width - 32; anchors { bottom: parent.bottom; bottomMargin: 38 } height: 5; radius: 2.5; color: "#40ffffff"; Rectangle { width: parent.width * t.modelData[5]; height: 5; radius: 2.5; color: "#fff" } } Letra { x: 16; anchors { bottom: parent.bottom; bottomMargin: 13 } text: "Uso de la gráfica"; font.pixelSize: 13; opacity: 0.9 }
                MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: h.pon(t.modelData[0]) } } } } ]
    izquierda: Tarjeta { titulo: "A tu gusto"
        Fila { dice: "Velocidad"; Deslizador { dice: "Velocidad de las animaciones"; pasos: 8; valor: h.vel === 0 ? 1 : Math.max(0, Math.min(1, (2 - h.vel) / 1.75)); onSuelta: v => h.ponVel(v > 0.99 ? 0.25 : Math.round((2 - v * 1.75) * 100) / 100) } }
        FilaSi { dice: "Ventanas que se estiran al moverlas"; puesto: h.gota; onCambia: v => h.ponGota(v) }
        FilaSi { dice: "El icono respira mientras abre"; puesto: h.rebota; onCambia: v => h.ponRebota(v) }
        FilaMenu { dice: "Al guardar una ventana"; elegida: h.abre; opciones: [{ id: "lampara", dice: "Genio" }, { id: "encoge", dice: "Se encoge" }, { id: "nada", dice: "Desaparece" }]; onElige: v => h.ponAbre(v) } }
    derecha: Tarjeta { titulo: "Que Onda decida"
        Fila { dice: "Elegir según mi PC"; abajo: h.nota || "Mira la gráfica y la memoria"; Boton { dice: "Elegir"; fuerte: true; onToque: h.elige() } }
        Fila { dice: "Ver un ejemplo"; abajo: "Guarda esta ventana y la trae de vuelta"; Boton { dice: "Ver"; onToque: { ventana.showMinimized(); vuelve.restart() } } } }
    Timer { id: vuelve; interval: 1300; onTriggered: { ventana.showNormal(); ventana.raise(); ventana.requestActivate() } }
}
