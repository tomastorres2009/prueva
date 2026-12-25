import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
Hoja { id: h
    readonly property var a: app.analisis
    FolderDialog { id: carpeta; title: "Carpeta para analizar"; onAccepted: app.analiza([decodeURIComponent(selectedFolder.toString().replace(/^file:\/\//, ""))]) }
    arriba: Rectangle { Layout.fillWidth: true; implicitHeight: ca.implicitHeight + 34; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        ColumnLayout { id: ca; anchors { left: parent.left; right: parent.right; margins: 20; verticalCenter: parent.verticalCenter } spacing: 12
            RowLayout { Layout.fillWidth: true; spacing: 16
                Escudo { lado: 64; nivel: app.pendientes.length ? 2 : 0; gira: app.analizando }
                Column { Layout.fillWidth: true; spacing: 2
                    Letra { width: parent.width; font.pixelSize: 19; font.weight: Font.DemiBold
                        text: h.a.fase === "motor" ? "Despertando el motor…" : h.a.fase === "contando" ? "Contando archivos…" : h.a.fase === "mirando" ? "Analizando, " + Math.floor(h.a.hechos * 100 / Math.max(1, h.a.total)) + " %" : h.a.fase === "listo" ? (h.a.amenazas.length ? h.a.amenazas.length + " amenaza" + (h.a.amenazas.length > 1 ? "s" : "") + " encontrada" + (h.a.amenazas.length > 1 ? "s" : "") : "No se encontraron amenazas") : h.a.fase === "parado" ? "Análisis detenido" : h.a.fase === "error" ? "No se pudo analizar" : "Analiza tu PC cuando quieras" }
                    Letra { width: parent.width; font.pixelSize: 13; opacity: 0.88; elide: Text.ElideMiddle
                        text: h.a.fase === "mirando" ? (h.a.archivo || "") : h.a.fase === "listo" ? h.a.hechos.toLocaleString(Qt.locale(), "f", 0) + " archivos en " + h.a.segundos + " segundos" + (h.a.omitidos ? ", " + h.a.omitidos + " sin permiso de lectura" : "") : h.a.fase === "error" ? "El motor todavía no está listo. Prueba en un minuto." : "El rápido mira por donde entran los virus y lo que está corriendo ahora" } }
                Boton { visible: app.analizando; dice: "Detener"; onToque: app.frena() }
                Boton { visible: app.pendientes.length > 0 && !app.analizando; dice: "Apartar todo"; fuerte: true; onToque: app.apartaTodo() } }
            Rectangle { visible: app.analizando; Layout.fillWidth: true; Layout.preferredHeight: 7; radius: 3.5; color: "#33ffffff"
                Rectangle { height: 7; radius: 3.5; color: app.acento; width: parent.width * (h.a.total ? h.a.hechos / h.a.total : 0.02); Behavior on width { NumberAnimation { duration: 200 } } } }
            Repeater { model: h.a.amenazas
                Rectangle { id: am; required property var modelData; Layout.fillWidth: true; Layout.preferredHeight: 52; radius: 14; color: modelData.aparte ? "#26ffffff" : "#59e2402c"
                    Glifo { x: 14; nombre: am.modelData.aparte ? "si" : "virus"; tam: 22; anchors.verticalCenter: parent.verticalCenter }
                    Column { x: 48; width: parent.width - 190; anchors.verticalCenter: parent.verticalCenter
                        Letra { width: parent.width; text: am.modelData.ruta.split("/").pop(); font.weight: Font.DemiBold; font.pixelSize: 14 }
                        Letra { width: parent.width; text: am.modelData.virus; font.pixelSize: 12; opacity: 0.88 } }
                    Letra { anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } font.pixelSize: 13; text: am.modelData.aparte ? "En cuarentena" : am.modelData.fallo ? "No se pudo apartar" : "Sin apartar" } } }
            RowLayout { visible: !app.analizando; Layout.fillWidth: true; spacing: 10
                Boton { dice: "Análisis rápido"; fuerte: !app.pendientes.length; enabled: app.estado.motor; onToque: app.analiza(["rapido"]) }
                Boton { dice: "Completo"; enabled: app.estado.motor; onToque: app.analiza(["completo"]) }
                Boton { dice: "Elegir carpeta"; enabled: app.estado.motor; onToque: carpeta.open() } } } }
    izquierda: Tarjeta { titulo: "Vigilancia"
        FilaSi { dice: "Vigilar en vivo"; abajo: app.estado.siempre ? "Bloquea antes de abrir" : "Revisa cada archivo apenas llega"; puesto: app.estado.vivo; onCambia: v => app.pide("Opcion", ["vivo", v], () => app.refresca()) }
        FilaSi { visible: app.estado.vivo; dice: "Motor siempre despierto"; abajo: "Bloquea antes de abrir, pero ocupa 1 GB de memoria"; puesto: !!app.estado.siempre; onCambia: v => app.pide("Opcion", ["siempre", v], () => app.refresca()) }
        FilaSi { dice: "Revisar las USB al conectarlas"; puesto: app.estado.usb; onCambia: v => app.pide("Opcion", ["usb", v], () => app.refresca()) }
        Fila { dice: "Qué vigila"; valor: "Descargas, escritorio e inicio" } }
    derecha: Tarjeta { titulo: "Firmas de virus"
        Fila { dice: "Última actualización"; valor: app.estado.bajando ? "Bajando…" : app.cuando(app.estado.firmas) }
        Fila { dice: "Se actualizan solas"; valor: "Todos los días" }
        Fila { dice: "Motor"; valor: app.estado.dormido ? "ClamAV, durmiendo" : app.estado.motor ? "ClamAV, encendido" : "ClamAV, despertando" } }
}
