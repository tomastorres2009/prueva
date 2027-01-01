import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property int cuantas: -1; property string version: ""; property string vista: ""; property string error: ""; property string paso: ""; property real va: 0; property var e: ({}); property bool listo: false
    readonly property bool ocupada: paso !== ""
    function lee(t) { try { return JSON.parse(t) } catch (x) { return {} } }
    property var l: []; property bool abierta: false; property string dijo: ""; property bool soloFlat: false
    Motor { id: m; onListo: (q, bien) => { if (q === "apt" && bien && h.l.some(x => x.tipo === "flatpak")) { h.reiniciar = m.reinicia; corre("flatpak", ["al-dia-flatpak"], false); return } h.reiniciar = h.reiniciar || m.reinicia; if (bien && q !== "busca") h.dijo = h.reiniciar ? "Listo. Reinicia cuando puedas para terminar" : "Listo, todo quedó al día"; h.mira() } } property bool reiniciar: false
    function alDia() { dijo = ""; h.l.some(x => x.tipo === "apt") ? m.corre("apt", ["al-dia"], true) : m.corre("flatpak", ["al-dia-flatpak"], false) }
    function mira() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/instala.py", "mira", "todo"], t => { const r = h.lee(t); h.l = r.l || []; h.cuantas = h.l.length; if (r.vista) h.vista = new Date(r.vista * 1000).toLocaleString(Qt.locale(), "d 'de' MMMM, h:mm ap") }); sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/nueva.py", "estado"], t => { h.e = h.lee(t); h.listo = !!h.e.reinicia }) }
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
            Letra { visible: !h.ocupada; width: parent.width; font.pixelSize: 14; opacity: 0.94; wrapMode: Text.Wrap; maximumLineCount: 2; text: h.error || (h.listo ? "Lo nuevo ya está puesto" : h.e.lista ? h.e.nota || "Ya se descargó" : "Onda " + h.version + ". Las versiones nuevas se descargan solas") }
            Rectangle { visible: h.ocupada; width: parent.width; height: 6; radius: 3; color: "#38ffffff"; Rectangle { height: 6; radius: 3; color: ventana.acento; width: parent.width * h.va; Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: ya; visible: !h.ocupada; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: h.listo ? "Reiniciar" : h.e.lista ? "Actualizar" : "Buscar"; fuerte: h.listo || !!h.e.lista; onToque: h.listo ? sis.abre(["qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt", "promptReboot"]) : h.e.lista ? h.instala() : h.busca() } },
      Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 72; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#33ffffff"
        Loseta { id: ap; x: 25; lado: 44; glifo: "apps"; tono: "#1787a8"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: ap.right; leftMargin: 26; right: ab.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 2
            Letra { width: parent.width; font.weight: Font.DemiBold; font.pixelSize: 16; text: h.cuantas < 0 ? "Revisando apps y sistema" : h.cuantas === 0 ? "Apps y sistema al día" : h.cuantas === 1 ? "Un programa por actualizar" : h.cuantas + " programas por actualizar" } Letra { width: parent.width; font.pixelSize: 13; opacity: 0.94; text: h.vista ? "Última revisión: " + h.vista : "" } }
        Boton { id: ab; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } enabled: !m.anda && h.cuantas >= 0; dice: m.cual === "busca" ? "Buscando…" : m.anda ? "Actualizando…" : h.cuantas > 0 ? "Actualizar todo" : "Buscar"; fuerte: h.cuantas > 0 && !h.e.lista; onToque: h.cuantas > 0 ? h.alDia() : m.corre("busca", ["busca"], true) } },
      Dicho { texto: m.error || h.dijo; bien: !m.error },
      Tarjeta { visible: m.anda && m.cual !== "busca"; titulo: m.cual === "flatpak" ? "Apps de la Tienda" : "Programas y sistema"; Avance { paso: m.paso; va: m.va; baja: m.baja } },
      Tarjeta { visible: h.l.length > 0; titulo: "Lo que se va a actualizar"
        Repeater { model: h.abierta ? h.l : h.l.slice(0, 5); Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; abajo: modelData.de ? modelData.de.split("-")[0] + " a " + modelData.a.split("-")[0] : ""; valor: modelData.seguro ? "Seguridad" : "" } }
        Fila { visible: h.l.length > 5; dice: h.abierta ? "Ver menos" : "Ver las " + h.l.length; flecha: true; onToque: h.abierta = !h.abierta } } ]
    izquierda: Tarjeta { titulo: "Cómo actualizar"
        FilaSi { dice: "Actualizar las apps solas"; abajo: "Se instalan al reiniciar"; archivo: "PlasmaDiscoverUpdates"; grupo: "Global"; clave: "UseUnattendedUpdates" }
        FilaMenu { dice: "Cada cuánto buscar"; elegida: String(sis.lee("PlasmaDiscoverUpdates", "Global", "RequiredNotificationInterval", 86400)); opciones: [{ id: "86400", dice: "Cada día" }, { id: "604800", dice: "Cada semana" }, { id: "2592000", dice: "Cada mes" }]; onElige: v => { elegida = v; sis.pon("PlasmaDiscoverUpdates", "Global", "RequiredNotificationInterval", Number(v)) } }
        Fila { dice: "Drivers y núcleo"; flecha: true; onToque: ventana.irA("b-nucleo") } }
    derecha: Tarjeta { titulo: "Si algo falla"
        Fila { dice: "Volver a como estaba"; abajo: "Antes de actualizar se guarda un punto"; flecha: true; onToque: ventana.irA("d-volver") }
        Fila { dice: "Novedades y reportar un error"; flecha: true; onToque: ventana.irA("b-proyecto") } }
}
