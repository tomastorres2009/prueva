import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
Hoja { id: h
    readonly property var cosas: [["ventanas", "Ver todas las ventanas"], ["escritorio", "Mostrar el escritorio"], ["inicio", "Abrir el inicio"], ["esparki", "Llamar a Esparki"], ["repartir", "Repartir las ventanas"], ["mano", "Ventana con una mano"], ["portapapeles", "Portapapeles"], ["recoge", "Recoger texto de la pantalla"], ["captura", "Capturar la pantalla"], ["elegir", "Elegir qué capturar"], ["grabar", "Grabar la pantalla"], ["pausa", "Pausar o seguir la música"], ["siguiente", "Siguiente canción"], ["bloquear", "Bloquear"], ["nada", "No hacer nada"]].map(x => ({ id: x[0], dice: x[1] }))
    property var panel: ({}); Component.onCompleted: panel = sis.tactil()
    // El movimiento de los dedos, dibujado y repetido
    component Gesto: Rectangle { id: g; property string clave; property string de; property string dedos; property int cuantos: 3; property real dx: 0; property real dy: 0; property real junta: 0; property bool quietos: false; property bool fijo: false; property string fijoDice
        property string cual: fijo ? "" : String(sis.lee("kwinrc", "Script-onda-gestos", clave, de))
        Layout.fillWidth: true; Layout.preferredHeight: 112; radius: 20; color: z.containsMouse && !fijo ? "#2effffff" : "#1affffff"; border.width: 1; border.color: "#38ffffff"
        Accessible.role: Accessible.Button; Accessible.name: dedos + ": " + titulo.text; Accessible.onPressAction: abre()
        activeFocusOnTab: !fijo; Keys.onReturnPressed: abre(); Keys.onSpacePressed: abre()
        function abre() { if (!fijo) ventana.despliega(ancla, h.cosas, cual, v => { cual = v; sis.pon("kwinrc", "Script-onda-gestos", clave, v); sis.kwin() }) }
        Rectangle { id: pad; x: 14; width: 116; height: 84; anchors.verticalCenter: parent.verticalCenter; radius: 14; color: "#24ffffff"; border.width: 1; border.color: "#73ffffff"; clip: true
            property real va: 0; SequentialAnimation on va { running: g.visible && !ventana.quieto; loops: Animation.Infinite; PauseAnimation { duration: 500 } NumberAnimation { from: 0; to: 1; duration: 900; easing.type: Easing.InOutCubic } PauseAnimation { duration: 500 } NumberAnimation { to: 0; duration: 0 } }
            Repeater { model: g.cuantos; Rectangle { required property int index; readonly property real t: ventana.quieto ? 0.5 : pad.va; readonly property real an: index / g.cuantos * 2 * Math.PI + 0.78; readonly property real r: g.junta > 0 ? 32 - 22 * t : g.junta < 0 ? 10 + 22 * t : 0
                width: 13; height: 13; radius: 7; color: ventana.acento; border.width: 1; border.color: "#ffffff"; opacity: ventana.quieto ? 1 : g.quietos ? Math.min(1, t * 5) : Math.min(1, 1.6 - Math.abs(t - 0.5) * 1.6)
                Rectangle { visible: g.quietos && !ventana.quieto; anchors.centerIn: parent; width: 13 + 20 * parent.t; height: width; radius: width / 2; color: "transparent"; border.width: 1.5; border.color: "#ffffff"; opacity: 1 - parent.t }
                x: pad.width / 2 - 6.5 + (g.junta ? Math.cos(an) * r * 1.25 : (index - (g.cuantos - 1) / 2) * 19 + g.dx * (t - 0.5) * 44); y: pad.height / 2 - 6.5 + (g.junta ? Math.sin(an) * r : Math.abs(index - (g.cuantos - 1) / 2) * 4 + g.dy * (t - 0.5) * 44) } } }
        Column { x: 146; width: parent.width - 162; anchors.verticalCenter: parent.verticalCenter; spacing: 4
            Letra { id: titulo; width: parent.width; text: g.fijo ? g.fijoDice : (h.cosas.find(c => c.id === g.cual) || { dice: "" }).dice; font.pixelSize: 16; font.weight: Font.DemiBold }
            Letra { width: parent.width; text: g.dedos; font.pixelSize: 14; opacity: 0.94 }
            Letra { id: ancla; text: g.fijo ? "Sigue a tus dedos" : "Cambiar ›"; font.pixelSize: 13; opacity: g.fijo ? 0.8 : 1 } }
        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; enabled: !g.fijo; cursorShape: Qt.PointingHandCursor; onClicked: g.abre() } }
    izquierda: [ Gesto { clave: "TresArriba"; de: "ventanas"; dedos: "Tres dedos arriba"; dy: -1 }, Gesto { clave: "TresAbajo"; de: "escritorio"; dedos: "Tres dedos abajo"; dy: 1 }, Gesto { fijo: true; fijoDice: "Cambiar de escritorio"; dedos: "Tres dedos a los lados"; dx: 1 }, Gesto { clave: "CuatroJuntos"; de: "inicio"; dedos: "Juntar cuatro dedos"; cuantos: 4; junta: 1 }, Gesto { clave: "CuatroAbiertos"; de: "repartir"; dedos: "Abrir cuatro dedos"; cuantos: 4; junta: -1 },
        Letra { visible: !h.panel.ruta; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "No veo un panel táctil en esta PC. Lo que elijas queda guardado para cuando haya uno." } ]
    derecha: [ Gesto { clave: "CuatroQuietos"; de: "elegir"; dedos: "Dejar cuatro dedos quietos"; cuantos: 4; quietos: true }, Gesto { clave: "CuatroAbajo"; de: "captura"; dedos: "Cuatro dedos abajo"; cuantos: 4; dy: 1 }, Gesto { clave: "CuatroArriba"; de: "esparki"; dedos: "Cuatro dedos arriba"; cuantos: 4; dy: -1 },
        Tarjeta { titulo: "Esquinas de la pantalla"
            Repeater { model: [["EsquinaArribaIzq", "Arriba a la izquierda", "ventanas"], ["EsquinaArribaDer", "Arriba a la derecha", "nada"], ["EsquinaAbajoIzq", "Abajo a la izquierda", "nada"], ["EsquinaAbajoDer", "Abajo a la derecha", "nada"]]
                FilaMenu { required property var modelData; required property int index; linea: index > 0; dice: modelData[1]; opciones: h.cosas; property string cual: String(sis.lee("kwinrc", "Script-onda-gestos", modelData[0], modelData[2])); elegida: cual; onElige: v => { cual = v; sis.pon("kwinrc", "Script-onda-gestos", modelData[0], v); sis.kwin() } } }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "Lleva el puntero hasta la esquina y empuja." } } ]
}
