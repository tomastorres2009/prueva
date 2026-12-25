import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: ({ tipos: [], mios: [] }); property string tipo: "web"; property string nota: ""; property bool mal: false; property bool anda: false
    function lee() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/proyecto.py", "tipos"], t => { try { h.d = JSON.parse(t) } catch (e) { } }) } Component.onCompleted: lee()
    function crea() { if (anda || !campo.text.trim()) return; anda = true; nota = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/proyecto.py", "nuevo", tipo, campo.text.trim()], t => { h.anda = false; let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } h.mal = !!r.error; h.nota = r.error || "Listo. Para probarlo: " + r.corre; if (!r.error) campo.text = ""; h.lee() }) }
    izquierda: Tarjeta { titulo: "Proyecto nuevo"
        Repeater { model: h.d.tipos; Rectangle { id: q; required property var modelData; readonly property bool es: h.tipo === modelData.id; Layout.fillWidth: true; Layout.bottomMargin: 6; implicitHeight: 54; radius: 16; color: es ? "#4dffffff" : qz.containsMouse ? "#26ffffff" : "#14ffffff"; border.width: es ? 1.5 : 0; border.color: "#90ffffff"; Accessible.role: Accessible.RadioButton; Accessible.name: modelData.dice; Accessible.checked: es
            Loseta { id: ql; x: 12; glifo: q.modelData.glifo; tono: q.modelData.tono; anchors.verticalCenter: parent.verticalCenter } Column { x: 56; width: parent.width - 70; anchors.verticalCenter: parent.verticalCenter; Letra { width: parent.width; text: q.modelData.dice; font.weight: Font.DemiBold } Letra { width: parent.width; text: q.modelData.sub; font.pixelSize: 13; opacity: 0.88 } } MouseArea { id: qz; anchors.fill: parent; hoverEnabled: true; onClicked: h.tipo = q.modelData.id } } }
        RowLayout { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 8; spacing: 8; Campo { id: campo; Layout.fillWidth: true; pista: "Nombre"; onAcepta: h.crea() } Boton { dice: h.anda ? "Creando" : "Crear"; fuerte: true; enabled: !h.anda && campo.text.trim() !== ""; onToque: h.crea() } }
        Letra { visible: h.nota !== ""; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; color: h.mal ? "#ffd0c8" : "#ffffff"; text: h.nota } }
    derecha: [ Tarjeta { titulo: "Tus proyectos"
            Repeater { model: h.d.mios; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; Row { spacing: 6; Boton { dice: "Carpeta"; onToque: sis.abre(["onda-archivos", modelData.ruta]) } Boton { dice: "Abrir"; fuerte: true; onToque: sis.abre(["code", modelData.ruta]) } } } }
            Fila { visible: h.d.mios.length === 0; linea: false; dice: "Aún no tienes"; abajo: "Quedan en tu carpeta Proyectos" } },
        Tarjeta { titulo: "Ya viene listo"
            Fila { linea: false; dice: "VS Code, Git y GitHub"; valor: "Instalados" } Fila { dice: "Python, C++ y Java"; valor: "Instalados" } Fila { dice: "Docker y PostgreSQL"; valor: "Instalados" } Fila { dice: "Modo programar"; abajo: "Aspecto y apps para escribir código"; flecha: true; onToque: sis.abre(["onda-ajustes", "modos"]) } } ]
}
