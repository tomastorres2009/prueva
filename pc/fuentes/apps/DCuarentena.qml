import QtQuick
import QtQuick.Layouts
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property var lista: []; property string error: ""
    function lee() { app.pide("Cuarentena", [], t => { if (t) h.lista = JSON.parse(t) }); app.refresca() }
    Component.onCompleted: lee()
    Connections { target: sis; function onAviso() { h.lee() } }
    ColumnLayout { id: c; width: h.width - 6; spacing: 12
        Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; opacity: 0.9; text: "Acá quedan los archivos bloqueados. No pueden abrirse ni ejecutarse. Si uno era tuyo y no tenía nada, puedes recuperarlo." }
        Letra { visible: h.error; Layout.fillWidth: true; text: h.error; font.pixelSize: 14; color: "#ffd0c8" }
        Tarjeta { visible: h.lista.length > 0
            Repeater { model: h.lista
                Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData.ruta.split("/").pop(); abajo: modelData.virus + ", " + app.cuando(modelData.hora).toLowerCase()
                    Boton { dice: "Recuperar"; onToque: app.pide("Restaura", [f.modelData.id], (t, e) => { h.error = t ? "Quedó en la carpeta «Restaurado de cuarentena» de tu usuario" : "No se recuperó: " + e; h.lee() }) }
                    Boton { dice: "Borrar"; onToque: app.pide("Borra", [f.modelData.id], (t, e) => { h.error = t ? "" : e; h.lee() }) } } } }
        ColumnLayout { visible: h.lista.length === 0; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 70; spacing: 12
            Escudo { Layout.alignment: Qt.AlignHCenter; lado: 84 }
            Letra { Layout.alignment: Qt.AlignHCenter; text: "No hay nada en cuarentena"; font.pixelSize: 17; font.weight: Font.DemiBold } } }
}
