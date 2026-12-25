import QtQuick
import QtQuick.Layouts
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    readonly property var opciones: [
        { n: "Onda Defensa", p: "Gratis, ya instalada", t: "ClamAV más cortafuegos, parches automáticos, revisión de USB y cuarentena. Para la mayoría alcanza.", ya: true },
        { n: "Kaspersky para Linux", p: "De pago, con prueba gratis", t: "La opción para casa más completa en Linux: vigila en vivo, frena páginas falsas y cuida los pagos. No se vende en Estados Unidos.", u: "https://www.kaspersky.com" },
        { n: "Dr.Web Security Space", p: "De pago, con prueba gratis", t: "Vigila en vivo y filtra la web. Liviano, con versión para Linux de escritorio.", u: "https://www.drweb.com" },
        { n: "ESET Endpoint Antivirus", p: "De pago, para negocios", t: "Muy liviano. Se vende para empresas, no para una sola persona.", u: "https://www.eset.com" }]
    ColumnLayout { id: c; width: h.width - 6; spacing: 12
        Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; opacity: 0.92; text: "Usa un solo antivirus vigilando en vivo. Si instalas uno de pago, apaga la vigilancia de Onda en Antivirus para que no se estorben." }
        Repeater { model: h.opciones
            Rectangle { id: o; required property var modelData; Layout.fillWidth: true; implicitHeight: col.implicitHeight + 28; radius: 20; color: modelData.ya ? "#332fa57c" : "#1affffff"; border.width: 1; border.color: modelData.ya ? "#8c5fe0b0" : "#38ffffff"
                Column { id: col; x: 18; width: parent.width - 200; anchors.verticalCenter: parent.verticalCenter; spacing: 3
                    Letra { width: parent.width; text: o.modelData.n; font.pixelSize: 17; font.weight: Font.DemiBold }
                    Letra { width: parent.width; text: o.modelData.p; font.pixelSize: 13; opacity: 0.94 }
                    Letra { width: parent.width; text: o.modelData.t; font.pixelSize: 14; font.weight: Font.Normal; wrapMode: Text.WordWrap } }
                Boton { visible: !o.modelData.ya; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: "Ir a su página"; onToque: Qt.openUrlExternally(o.modelData.u) }
                Letra { visible: !!o.modelData.ya; anchors { right: parent.right; rightMargin: 24; verticalCenter: parent.verticalCenter } text: "La que usas"; font.weight: Font.DemiBold } } } }
}
