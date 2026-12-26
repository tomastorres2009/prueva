import QtQuick
import QtQuick.Layouts
// Escaner por USB o por wifi. Se juntan las hojas que hagan falta y se guardan en un PDF o como fotos.
Hoja { id: h
    property var l: []; property bool busca: true; property string cual: ""; property string tinta: "color"; property string puntos: "300"; property var hojas: []
    property bool anda: false; property real parte: 0; property string paso: ""; property string dijo: ""; property bool mal: false; property string hecho: ""
    function mira() { busca = true; app.hace(["escaner"], r => { busca = false; l = r.l || []; if (!l.some(x => x.id === cual)) cual = l.length ? l[0].id : "" }) }
    function empieza() { if (!cual || anda) return; anda = true; mal = false; dijo = ""; hecho = ""; parte = 0; paso = "Encendiendo el escáner"; sis.sigue("escaner", app.py.concat(["escanea", cual, tinta, puntos])) }
    function guarda(como) { app.hace(["guarda", como].concat(hojas), r => { if (r.error) { mal = true; dijo = r.error } else { mal = false; dijo = como === "pdf" ? "Guardado en Documentos" : r.hecho.length > 1 ? "Guardadas en Imágenes" : "Guardada en Imágenes"; hecho = r.hecho[0]; hojas = [] } }) }
    Component.onCompleted: mira(); Component.onDestruction: sis.para("escaner")
    Connections { target: sis
        function onLinea(id, t) { if (id !== "escaner") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.paso) { h.paso = r.paso; h.parte = r.parte || 0 } else if (r.error) { h.mal = true; h.dijo = r.error } else if (r.hoja) h.hojas = h.hojas.concat([r.hoja]) }
        function onTermino(id, c) { if (id === "escaner") { h.anda = false; if (c !== 0 && !h.dijo) { h.mal = true; h.dijo = "No se terminó. Vuelve a probar" } } } }
    izquierda: Tarjeta { titulo: h.l.length ? "Escáner" : "Conecta tu escáner"
        Repeater { model: h.l; Fila { id: e; required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; flecha: h.l.length > 1; onToque: h.cual = modelData.id; Glifo { visible: h.cual === e.modelData.id; nombre: "si"; tam: 17; grosor: 2.8; tinta: "#7be3b4"; anchors.verticalCenter: parent ? parent.verticalCenter : undefined } } }
        Letra { visible: !h.l.length; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.WordWrap; opacity: 0.94; text: h.busca ? "Buscando por USB y por el wifi…" : "No encontré ninguno. Préndelo y conéctalo por USB, o al mismo wifi que la PC." }
        Boton { visible: !h.busca; Layout.bottomMargin: 12; dice: "Buscar otra vez"; onToque: h.mira() }
        Segmentos { visible: h.l.length > 0; Layout.fillWidth: true; Layout.topMargin: 4; opciones: [{ id: "color", dice: "A color" }, { id: "gris", dice: "En grises" }]; elegida: h.tinta; onToque: v => h.tinta = v }
        Segmentos { visible: h.l.length > 0; Layout.fillWidth: true; Layout.topMargin: 10; opciones: [{ id: "150", dice: "Rápido" }, { id: "300", dice: "Normal" }, { id: "600", dice: "Para fotos" }]; elegida: h.puntos; onToque: v => h.puntos = v }
        Boton { visible: h.l.length > 0; Layout.topMargin: 12; Layout.bottomMargin: 14; Layout.alignment: Qt.AlignRight; fuerte: true; enabled: !h.anda; dice: h.anda ? "Escaneando…" : h.hojas.length ? "Escanear otra hoja" : "Escanear"; onToque: h.empieza() } }
    derecha: [ Tarjeta { visible: h.anda || h.dijo !== "" || h.hojas.length > 0; titulo: h.anda ? h.paso + "…" : h.dijo || (h.hojas.length === 1 ? "1 hoja lista" : h.hojas.length + " hojas listas")
            Rectangle { visible: h.anda; Layout.fillWidth: true; Layout.bottomMargin: 14; implicitHeight: 7; radius: 3.5; color: "#30ffffff"; Rectangle { height: 7; radius: 3.5; color: app.acento; width: parent.width * h.parte; Behavior on width { NumberAnimation { duration: 300 } } } }
            Flow { visible: h.hojas.length > 0; Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 10
                Repeater { model: h.hojas; Rectangle { id: p; required property string modelData; required property int index; width: 104; height: 140; radius: 10; color: "#20000000"; border.width: 1; border.color: "#50ffffff"; clip: true
                    Image { anchors { fill: parent; margins: 4 } source: sis.direccion(p.modelData); sourceSize.width: 220; fillMode: Image.PreserveAspectFit; asynchronous: true }
                    Botoncito { anchors { right: parent.right; top: parent.top; margins: 4 } glifo: "x"; dice: "Quitar la hoja " + (p.index + 1); color: "#c0301840"; onToque: h.hojas = h.hojas.filter((x, i) => i !== p.index) } } } }
            RowLayout { visible: h.hojas.length > 0 && !h.anda; Layout.fillWidth: true; Layout.bottomMargin: 14; spacing: 8; Item { Layout.fillWidth: true } Boton { dice: "Como fotos"; onToque: h.guarda("jpg") } Boton { dice: h.hojas.length > 1 ? "Un solo PDF" : "Guardar PDF"; fuerte: true; onToque: h.guarda("pdf") } }
            RowLayout { visible: h.hecho !== "" && !h.anda; Layout.bottomMargin: 14; spacing: 8; Boton { dice: "Abrir"; fuerte: true; onToque: sis.abre(["xdg-open", h.hecho]) } Boton { dice: "Ver en su carpeta"; onToque: sis.abre(["onda-archivos", "elige\n" + h.hecho]) } } },
        Tarjeta { titulo: "Sin escáner también se puede"; Fila { linea: false; dice: "Con la cámara o el celular"; abajo: "Endereza la hoja y la deja como PDF"; flecha: true; onToque: sis.abre(["onda-camara"]) } } ]
}
