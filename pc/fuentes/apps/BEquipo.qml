import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: null; property bool anda: false; property var qr: []; property bool armando: false
    function mira() { if (anda) return; anda = true; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/revisa.py"], t => { h.anda = false; try { h.d = JSON.parse(t) } catch (e) { } }) } Component.onCompleted: { mira(); pedido() }
    function codigo() { if (armando) return; armando = true; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/revisa.py", "qr"], t => { h.armando = false; try { h.qr = JSON.parse(t).qr } catch (e) { } }) }
    function pedido() { if (app.codigoYa) { app.codigoYa = false; codigo() } } Connections { target: app; function onCodigoYaChanged() { h.pedido() } }
    readonly property var malos: d ? d.l.filter(x => !x.bien) : []; readonly property int corte: d ? Math.ceil(d.l.length / 2) : 0
    component Parte: Fila { id: f; property var p: ({ dice: "", bien: true, arreglo: "" }); dice: p.dice; abajo: p.arreglo; Rectangle { width: 26; height: 26; radius: 13; color: f.p.bien ? "#1f8a66" : "#c9661a"; anchors.verticalCenter: parent ? parent.verticalCenter : undefined; Glifo { anchors.centerIn: parent; nombre: f.p.bien ? "si" : "alerta"; tam: 15 } } }
    arriba: [ Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 100; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 56; glifo: h.d && !h.malos.length ? "si" : "equipo"; tono: h.d && h.malos.length ? "#c9661a" : "#1f8a66"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: !h.d ? "Revisando tu PC" : !h.malos.length ? "Todo anda" : h.malos.length === 1 ? "Falta una cosa" : "Faltan " + h.malos.length + " cosas" } Letra { width: parent.width; font.pixelSize: 14; text: h.d ? h.d.modelo + ", núcleo " + h.d.nucleo : "Tarda unos segundos" } }
        Boton { id: bo; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: h.anda ? "Mirando" : "Revisar otra vez"; enabled: !h.anda; onToque: h.mira() } },
        Tarjeta { visible: !!h.d; titulo: ""
            Fila { linea: false; dice: "Mandar el detalle desde el celular"; abajo: "Sirve aunque la PC no tenga internet"; Boton { dice: h.armando ? "Preparando" : h.qr.length ? "Ocultar" : "Ver código"; enabled: !h.armando; onToque: { if (h.qr.length) h.qr = []; else h.codigo() } } }
            Pliegue { abierto: h.qr.length > 0
                CodigoQr { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 6; readonly property int lado: Math.max(3, Math.min(5, Math.floor(620 / Math.max(1, filas.length)))) * filas.length + 26; Layout.preferredWidth: lado; Layout.preferredHeight: lado; filas: h.qr; dice: "Código QR con lo que falla en esta PC" }
                Letra { Layout.fillWidth: true; Layout.margins: 14; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Léelo con la cámara del celular, copia el texto y mándalo. No lleva tu nombre, tus redes ni tus archivos." } } } ]
    izquierda: Tarjeta { visible: !!h.d; titulo: h.malos.length ? "Primero lo que falta" : "Partes"; Repeater { model: h.d ? h.d.l.slice().sort((a, b) => a.bien - b.bien).slice(0, h.corte) : []; Parte { required property var modelData; required property int index; linea: index > 0; p: modelData } } }
    derecha: [ Tarjeta { visible: !!h.d; titulo: "Y lo demás"; Repeater { model: h.d ? h.d.l.slice().sort((a, b) => a.bien - b.bien).slice(h.corte) : []; Parte { required property var modelData; required property int index; linea: index > 0; p: modelData } } },
        Tarjeta { visible: h.malos.length > 0; titulo: "Para arreglarlo"; Fila { linea: false; dice: "Drivers y núcleo"; flecha: true; onToque: app.pagina = "nucleo" } Fila { dice: "Red y Bluetooth"; flecha: true; onToque: sis.abre(["onda-ajustes", "red"]) } } ]
}
