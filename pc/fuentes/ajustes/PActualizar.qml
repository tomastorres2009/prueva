import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property int cuantas: -1; property string version: ""; property string vista: ""
    function mira() { cuantas = -1; sis.corre("LC_ALL=C apt list --upgradable 2>/dev/null | grep -c /", t => h.cuantas = Number(t)); sis.corre("stat -c %Y /var/lib/apt/lists 2>/dev/null", t => { const d = new Date(Number(t) * 1000); h.vista = d.toLocaleString(Qt.locale(), "d 'de' MMMM, h:mm") }) }
    Component.onCompleted: { mira(); sis.corre(". /etc/os-release; echo ${VERSION%% *}", t => h.version = t) }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 86; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Image { id: lo; x: 16; width: 54; height: 54; sourceSize: Qt.size(108, 108); source: "file:///usr/share/icons/hicolor/scalable/apps/onda.svg"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 14; right: ya.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 2
            Letra { width: parent.width; font.pixelSize: 19; font.weight: Font.DemiBold; text: h.cuantas < 0 ? "Revisando…" : h.cuantas === 0 ? "Onda está al día" : h.cuantas === 1 ? "Hay una actualización" : "Hay " + h.cuantas + " actualizaciones" }
            Letra { width: parent.width; font.pixelSize: 14; opacity: 0.85; text: "Onda " + h.version + (h.vista ? ". Última revisión: " + h.vista : "") } }
        Boton { id: ya; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: h.cuantas > 0 ? "Actualizar" : "Buscar ahora"; fuerte: h.cuantas > 0; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
    izquierda: Tarjeta { titulo: "Cómo actualizar"
        FilaSi { dice: "Actualizar solo"; abajo: "Se instala al reiniciar"; archivo: "PlasmaDiscoverUpdates"; grupo: "Global"; clave: "UseUnattendedUpdates" }
        Fila { dice: "Cada cuánto buscar"; flecha: true; onToque: ventana.abreKde("kcm_updates") }
        Fila { dice: "Drivers y firmware"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
    derecha: Tarjeta { titulo: "Si algo falla"
        Fila { dice: "Revisar mi equipo"; abajo: "Gráfica, wifi, sonido y lo demás"; flecha: true; onToque: sis.abre(["konsole", "--hold", "-e", "onda-revisar"]) }
        Fila { dice: "Informar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") } }
}
