import QtQuick
import QtQuick.Layouts
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property var lista: []
    function lee() { sis.corre("tail -n 60 /var/lib/onda-defensa/historial.jsonl 2>/dev/null", t => { const l = []; t.split("\n").forEach(x => { try { l.unshift(JSON.parse(x)) } catch (e) {} }); h.lista = l }) }
    Component.onCompleted: lee()
    Connections { target: sis; function onAviso() { h.lee() } }
    ColumnLayout { id: c; width: h.width - 6; spacing: 12
        Tarjeta { visible: h.lista.length > 0
            Repeater { model: h.lista
                Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData.titulo; abajo: modelData.texto || modelData.virus || ""; valor: app.cuando(modelData.hora)
                    Rectangle { width: 9; height: 9; radius: 4.5; anchors.verticalCenter: parent ? parent.verticalCenter : undefined; color: ({ peligro: "#ff5a4a", cuidado: "#f2a53a", bien: "#3cc48f" })[f.modelData.tipo] || "#8fb8ff" } } } }
        Letra { visible: !h.lista.length; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 90; text: "Todavía no pasó nada"; font.pixelSize: 17; font.weight: Font.DemiBold } }
}
