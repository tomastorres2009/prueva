import QtQuick
import QtQuick.Layouts
// Lo que en Windows hace Armoury Crate: que grafica dibuja, cuanta potencia y la pantalla. Solo sale lo que esta PC deja cambiar.
Hoja { id: h
    property var q: null; readonly property bool algo: !!q && (!!q.grafica || q.rapida !== null || q.suena !== null || q.vatios.length > 0)
    function lee() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "placa"], t => { const r = app.json(t, null); if (r && r.vatios) h.q = r }) }
    function manda(a) { app.manda(a, () => h.lee()) }
    Component.onCompleted: lee()
    readonly property var nombres: ({ mixta: "Mixta", nvidia: "Solo NVIDIA", integrada: "Solo la integrada" })
    readonly property var cuenta: ({ mixta: "La integrada dibuja y la NVIDIA entra al jugar. Lo mejor para todos los días.", nvidia: "La pantalla va directo a la NVIDIA. Más fluida al jugar, gasta más batería.", integrada: "La NVIDIA queda apagada. La batería dura más, pero los juegos van lentos." })
    arriba: ColumnLayout { spacing: 10
        Rectangle { visible: app.nota !== ""; Layout.fillWidth: true; implicitHeight: 46; radius: 16; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"; Letra { x: 18; width: parent.width - 36; anchors.verticalCenter: parent.verticalCenter; text: app.nota } }
        Tarjeta { visible: h.q !== null && !h.algo; Layout.fillWidth: true; titulo: "Tu PC no deja cambiar esto"; Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; opacity: 0.94; text: h.q && !h.q.nucleo && app.d && app.d.asus ? "Con el núcleo nuevo aparecen más ajustes de ASUS. Se cambia en Bienvenida, Drivers y núcleo." : "Los modos Silencioso, Equilibrado y Turbo sí funcionan. Están en Mi PC." } } }
    izquierda: [
        Tarjeta { visible: !!h.q && !!h.q.grafica; titulo: "Quién dibuja"
            Segmentos { Layout.fillWidth: true; Layout.bottomMargin: 8; elegida: h.q && h.q.grafica ? h.q.grafica.pedida || h.q.grafica.hoy : ""; opciones: h.q && h.q.grafica ? h.q.grafica.puede.map(x => ({ id: x, dice: h.nombres[x] })) : []; onToque: x => h.manda(["grafica", x]) }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.94; text: h.q && h.q.grafica ? h.cuenta[h.q.grafica.pedida || h.q.grafica.hoy] : "" }
            Fila { visible: !!h.q && !!h.q.grafica && h.q.grafica.pedida !== ""; dice: "Cambia al reiniciar"; abajo: h.q && h.q.grafica ? "Ahora: " + h.nombres[h.q.grafica.hoy] : ""; Boton { dice: "Reiniciar"; onToque: sis.llama("org.kde.LogoutPrompt", "/LogoutPrompt", "org.kde.LogoutPrompt", "promptReboot") } } },
        Tarjeta { visible: !!h.q && (h.q.rapida !== null || h.q.suena !== null); titulo: "Pantalla y encendido"
            Fila { visible: !!h.q && h.q.rapida !== null; linea: false; dice: "Respuesta rápida"; abajo: "Menos estela en juegos veloces"; Interruptor { dice: "Respuesta rápida"; puesto: !!h.q && h.q.rapida === true; onToque: v => h.manda(["pantalla", v ? "si" : "no"]) } }
            Fila { visible: !!h.q && h.q.suena !== null; linea: !!h.q && h.q.rapida !== null; dice: "Sonido de ASUS al encender"; Interruptor { dice: "Sonido de ASUS al encender"; puesto: !!h.q && h.q.suena === true; onToque: v => h.manda(["sonido", v ? "si" : "no"]) } } }
    ]
    derecha: Tarjeta { visible: !!h.q && h.q.vatios.length > 0; titulo: "Potencia"
        Repeater { model: h.q ? h.q.vatios : []
            ColumnLayout { id: w; required property var modelData; property int v: modelData.hoy; Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 2
                RowLayout { Layout.fillWidth: true; Letra { Layout.fillWidth: true; text: w.modelData.dice } Letra { text: w.v + w.modelData.es; font.weight: Font.DemiBold } }
                Deslizador { Layout.fillWidth: true; dice: w.modelData.dice; readonly property int ancho: w.modelData.max - w.modelData.min; valor: (w.modelData.hoy - w.modelData.min) / ancho; onMueve: x => w.v = Math.round(w.modelData.min + x * ancho); onSuelta: h.manda(["vatios", w.modelData.id, String(w.v)]) } } }
        Fila { linea: true; dice: "Los límites los pone ASUS"; abajo: "Al cambiar de modo, la placa puede volver a los suyos"; Boton { visible: !!h.q && h.q.vatios.some(x => x.mia); dice: "De fábrica"; onToque: h.manda(["vatios", "normal"]) } } }
}
