import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property int cuantas: -1; property string version: ""; property string vista: ""; property string error: ""; property string paso: ""; property real va: 0; property var e: ({}); property bool listo: false
    readonly property bool ocupada: paso !== ""
    function lee(t) { try { return JSON.parse(t) } catch (x) { return {} } }
    function mira() { sis.corre("LC_ALL=C apt list --upgradable 2>/dev/null | grep -c /", t => h.cuantas = Number(t)); sis.corre("stat -c %Y /var/lib/apt/lists 2>/dev/null", t => { const d = new Date(Number(t) * 1000); h.vista = d.toLocaleString(Qt.locale(), "d 'de' MMMM, h:mm") }); sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/nueva.py", "estado"], t => { h.e = h.lee(t); h.listo = !!h.e.reinicia }) }
    function busca() { error = ""; paso = "Buscando"; va = 0; sis.ejecuta(["pkexec", "/usr/lib/onda/nueva.py", "busca"], t => { h.paso = ""; const r = h.lee(t); if (r.error) h.error = r.error; h.mira() }) }
    function instala() { error = ""; paso = "Preparando"; va = 0; sis.sigue("nueva", ["pkexec", "/usr/lib/onda/nueva.py", "instala"]) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "nueva" || t[0] !== "{") return; const r = h.lee(t); if (r.error) h.error = r.error; else if (r.paso) { h.paso = r.paso; h.va = r.va || 0 } else if (r.fin && !r.nada) h.listo = true }
        function onTermino(id, c) { if (id === "nueva") { h.paso = ""; if (c && !h.error) h.error = "No se pudo actualizar"; h.mira() } } }
    Component.onCompleted: { mira(); sis.corre("cat /usr/share/onda/version", t => h.version = t.trim()) }
    arriba: [ Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 104; radius: 22; color: h.e.lista && !h.listo ? "#33ff5a3c" : "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Image { id: lo; x: 18; width: 60; height: 60; sourceSize: Qt.size(120, 120); source: "file:///usr/share/icons/hicolor/scalable/apps/onda.svg"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 16; right: ya.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 19; font.weight: Font.DemiBold; text: h.ocupada ? h.paso : h.listo ? "Reinicia para terminar" : h.e.lista ? "Onda " + h.e.version + " está lista" : "Tienes la última Onda" }
            Letra { visible: !h.ocupada; width: parent.width; font.pixelSize: 14; opacity: 0.88; wrapMode: Text.Wrap; maximumLineCount: 2; text: h.error || (h.listo ? "Lo nuevo ya está puesto" : h.e.lista ? h.e.nota || "Ya se descargó" : "Onda " + h.version + ". Las versiones nuevas se descargan solas") }
            Rectangle { visible: h.ocupada; width: parent.width; height: 6; radius: 3; color: "#38ffffff"; Rectangle { height: 6; radius: 3; color: ventana.acento; width: parent.width * h.va; Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: ya; visible: !h.ocupada; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: h.listo ? "Reiniciar" : h.e.lista ? "Actualizar" : "Buscar"; fuerte: h.listo || !!h.e.lista; onToque: h.listo ? sis.abre(["qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt", "promptReboot"]) : h.e.lista ? h.instala() : h.busca() } },
      Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 72; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#33ffffff"
        Loseta { id: ap; x: 25; lado: 44; glifo: "apps"; tono: "#1787a8"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: ap.right; leftMargin: 26; right: ab.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 2
            Letra { width: parent.width; font.weight: Font.DemiBold; font.pixelSize: 16; text: h.cuantas < 0 ? "Revisando apps y sistema" : h.cuantas === 0 ? "Apps y sistema al día" : h.cuantas === 1 ? "Un programa por actualizar" : h.cuantas + " programas por actualizar" } Letra { width: parent.width; font.pixelSize: 13; opacity: 0.85; text: h.vista ? "Última revisión: " + h.vista : "" } }
        Boton { id: ab; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: h.cuantas > 0 ? "Ver" : "Buscar"; fuerte: h.cuantas > 0 && !h.e.lista; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } } ]
    izquierda: Tarjeta { titulo: "Cómo actualizar"
        FilaSi { dice: "Actualizar las apps solas"; abajo: "Se instalan al reiniciar"; archivo: "PlasmaDiscoverUpdates"; grupo: "Global"; clave: "UseUnattendedUpdates" }
        Fila { dice: "Cada cuánto buscar"; flecha: true; onToque: ventana.abreKde("kcm_updates") }
        Fila { dice: "Drivers y núcleo"; flecha: true; onToque: sis.abre(["onda-bienvenida", "nucleo"]) } }
    derecha: Tarjeta { titulo: "Si algo falla"
        Fila { dice: "Volver a como estaba"; abajo: "Antes de actualizar se guarda un punto"; flecha: true; onToque: sis.abre(["onda-defensa", "volver"]) }
        Fila { dice: "Novedades y reportar un error"; flecha: true; onToque: sis.abre(["onda-bienvenida", "proyecto"]) } }
}
