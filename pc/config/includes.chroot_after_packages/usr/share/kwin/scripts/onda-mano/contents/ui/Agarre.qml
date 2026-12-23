import QtQuick
import QtQuick.Window
import QtQuick.Shapes
import org.kde.kwin
import org.kde.kirigami as Kirigami
// La esquina que se jala y la burbuja del borde de una ventana.
Suelto { id: a
    property var ventana; property rect antes; property bool encima: false; property bool zurdo: false; property bool burbuja: false
    signal fuera()
    readonly property rect g: ventana ? ventana.frameGeometry : Qt.rect(0, 0, 1, 1)
    readonly property bool aca: ventana && (ventana.desktops.length === 0 || ventana.desktops.indexOf(Workspace.currentDesktop) >= 0)
    function area() { return Workspace.clientArea(KWin.PlacementArea, ventana) }
    function vuelve() { burbuja = false; ventana.minimized = false; ventana.keepAbove = encima; ventana.frameGeometry = antes; Workspace.activeWindow = ventana; fuera() }
    function guarda(izq) { const r = area(); globo.x = izq ? r.x - 14 : r.x + r.width - globo.width + 14; globo.y = Math.max(r.y + 20, Math.min(r.y + r.height - globo.height - 20, Workspace.cursorPos.y - globo.height / 2)); burbuja = true; ventana.minimized = true }
    function abre() {
        // Vuelve entera a la vista, aunque se haya empujado casi del todo afuera.
        const r = area(), v = ventana.frameGeometry; burbuja = false; ventana.minimized = false
        ventana.frameGeometry = Qt.rect(Math.max(r.x + 24, Math.min(r.x + r.width - v.width - 24, v.x)), Math.max(r.y + 24, Math.min(r.y + r.height - v.height - 24, v.y)), v.width, v.height); Workspace.activeWindow = ventana
    }
    Connections { target: a.ventana
        // Si se abre desde la barra de tareas, la burbuja se va sola; a pantalla completa, el modo termina.
        function onMinimizedChanged() { if (!a.ventana.minimized && a.burbuja) a.abre() }
        function onFullScreenChanged() { if (a.ventana.fullScreen) { a.ventana.keepAbove = a.encima; a.fuera() } } }

    Window { id: punta; width: 64; height: 64; color: "transparent"; flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
        title: "Agarre de Onda"; visible: a.ventana && !a.ventana.minimized && !a.burbuja && a.aca
        x: a.zurdo ? a.g.x - 8 : a.g.x + a.g.width - 56; y: a.g.y + a.g.height - 56
        Item { anchors.fill: parent; transform: Scale { origin.x: 32; xScale: a.zurdo ? -1 : 1 }
            Rectangle { anchors.centerIn: parent; width: 52; height: 52; radius: 26; color: raton.moviendo ? "#ccff6a4a" : raton.pressed ? "#99ff6a4a" : raton.containsMouse ? "#66ff6a4a" : "#00ff6a4a"; Behavior on color { ColorAnimation { duration: 150 } } }
            Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer; visible: !raton.moviendo; scale: raton.pressed ? 1.12 : 1; Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack } }
                ShapePath { strokeColor: "#40000000"; strokeWidth: 7; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathSvg { path: "M46 20v8a18 18 0 0 1-18 18h-8" } }
                ShapePath { strokeColor: "#ffffff"; strokeWidth: 5; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathSvg { path: "M46 20v8a18 18 0 0 1-18 18h-8" } } }
            Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer; visible: raton.moviendo
                ShapePath { strokeColor: "#ffffff"; strokeWidth: 3; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: "M32 17v30M17 32h30M27 22l5-5 5 5M27 42l5 5 5-5M22 27l-5 5 5 5M42 27l5 5-5 5" } } } }
        MouseArea { id: raton; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
            property point desde; property rect era; property bool moviendo: false; property bool jalo: false
            cursorShape: moviendo ? Qt.ClosedHandCursor : a.zurdo ? Qt.SizeBDiagCursor : Qt.SizeFDiagCursor
            onPressed: m => { desde = Workspace.cursorPos; era = Qt.rect(a.g.x, a.g.y, a.g.width, a.g.height); jalo = false; moviendo = m.button === Qt.RightButton; if (!moviendo) quieto.restart() }
            // Dejar apretado un momento cambia de agrandar a mover.
            Timer { id: quieto; interval: 320; onTriggered: if (raton.pressed && !raton.jalo) raton.moviendo = true }
            onPositionChanged: {
                if (!pressed) return
                const dx = Workspace.cursorPos.x - desde.x, dy = Workspace.cursorPos.y - desde.y
                if (!jalo && Math.abs(dx) + Math.abs(dy) < 6) return
                jalo = true; quieto.stop()
                if (moviendo) { a.ventana.frameGeometry = Qt.rect(era.x + dx, era.y + dy, era.width, era.height); return }
                // Crece o se achica sin deformarse, con la esquina contraria quieta.
                const r = a.area(), paso = ((a.zurdo ? -dx : dx) * era.width + dy * era.height) / (era.width * era.width + era.height * era.height)
                const menor = Math.max(a.ventana.minSize.width / era.width, a.ventana.minSize.height / era.height, 220 / era.width), mayor = Math.min(r.width / era.width, r.height / era.height)
                const f = Math.max(menor, Math.min(Math.max(menor, mayor), 1 + paso)), w = Math.round(era.width * f), h = Math.round(era.height * f)
                a.ventana.frameGeometry = Qt.rect(a.zurdo ? era.x + era.width - w : era.x, era.y, w, h)
            }
            onReleased: {
                quieto.stop(); const r = a.area(), x = Workspace.cursorPos.x, c = a.g.x + a.g.width / 2
                if (moviendo && jalo && (x <= r.x + 10 || c <= r.x)) a.guarda(true)
                else if (moviendo && jalo && (x >= r.x + r.width - 10 || c >= r.x + r.width)) a.guarda(false)
                moviendo = false
            }
            onDoubleClicked: a.vuelve()
            // Dos dedos en el panel tactil: la lleva a donde sea.
            onWheel: w => { const p = w.pixelDelta.x || w.pixelDelta.y ? w.pixelDelta : Qt.point(w.angleDelta.x / 3, w.angleDelta.y / 3); a.ventana.frameGeometry = Qt.rect(a.g.x + p.x, a.g.y + p.y, a.g.width, a.g.height) } } }

    Window { id: globo; width: 76; height: 76; color: "transparent"; visible: a.burbuja && a.aca; title: "Burbuja de Onda"; flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
        Rectangle { id: bola; anchors.centerIn: parent; width: 66; height: 66; radius: 33; border.width: 1.5; border.color: "#99ffffff"; scale: toque.pressed ? 0.92 : toque.containsMouse ? 1.06 : 1
            Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }
            gradient: Gradient { GradientStop { position: 0; color: "#d9a07ab8" } GradientStop { position: 1; color: "#d9583a78" } }
            Kirigami.Icon { anchors.centerIn: parent; width: 44; height: 44; source: a.ventana ? a.ventana.icon : "" } }
        MouseArea { id: toque; anchors.fill: parent; hoverEnabled: true; property real desdeY; property real eraY; property bool jalo: false; cursorShape: Qt.PointingHandCursor
            onPressed: { desdeY = Workspace.cursorPos.y; eraY = globo.y; jalo = false }
            onPositionChanged: if (pressed) { const d = Workspace.cursorPos.y - desdeY; if (Math.abs(d) > 6) jalo = true; if (jalo) { const r = a.area(); globo.y = Math.max(r.y, Math.min(r.y + r.height - globo.height, eraY + d)) } }
            onReleased: if (!jalo) a.abre() } }
}
