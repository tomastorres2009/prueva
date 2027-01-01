import QtQuick
import QtQuick.Layouts
Item { id: h
    readonly property var d: app.d || ({}); readonly property var suyas: (d.apps || []).filter(x => !x.propia); readonly property bool libre: app.paso === "" && !!d.listo
    Selector { id: elige; title: "Elegir la app"; nameFilters: ["Apps de Android (*.apk)"]; onAccepted: app.pone(decodeURIComponent(selectedFile.toString().replace("file://", ""))) }
    DropArea { anchors.fill: parent; onDropped: e => { const u = e.urls.length ? decodeURIComponent(e.urls[0].toString().replace("file://", "")) : ""; if (u.endsWith(".apk")) app.pone(u) } }
    Hoja { anchors { fill: parent; bottomMargin: 18 }
        arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 116; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Loseta { id: lo; x: 20; lado: 58; glifo: "celular"; tono: "#2f9a55"; anchors.verticalCenter: parent.verticalCenter }
            Column { anchors { left: lo.right; leftMargin: 18; right: bs.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: app.paso || (!app.d ? "Mirando" : !h.d.hay ? "Android no está en esta PC" : !h.d.listo ? "Preparando Android" : h.d.prendido ? "Android está despierto" : "Android está dormido") }
                Letra { width: parent.width; font.pixelSize: 14; wrapMode: Text.WordWrap; maximumLineCount: 2; opacity: 0.92; color: app.error ? "#ffd0c8" : "#ffffff"; text: app.error || (h.d.nvidia_cambio ? "Cambió tu controlador NVIDIA: hay que probarlo otra vez, abajo." : h.d.nvidia ? "Dibuja con tu NVIDIA." : h.d.solo_nvidia ? "Sin tu NVIDIA los juegos van lentos. Puedes prenderla abajo." : h.d.prendido ? "Apágalo cuando termines y libera la memoria." : "Despierta solo cuando abres una app.") } }
            Row { id: bs; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } spacing: 8
                Boton { visible: !!h.d.prendido; enabled: h.libre; dice: "Apagar"; onToque: app.manda(["apaga"], "Apagando Android") }
                Boton { enabled: h.libre; dice: "Abrir el celular"; fuerte: true; onToque: sis.abre(["onda-celular"]) } } }
        izquierda: Tarjeta { titulo: "Tus apps"
            Letra { visible: h.suyas.length === 0; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Abre un archivo APK, o suéltalo aquí. La app queda también en el menú de inicio." }
            Repeater { model: h.suyas; Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre
                Boton { visible: q.seguro; dice: "Cancelar"; onToque: q.seguro = false }
                Boton { id: q; property bool seguro: false; enabled: h.libre; dice: seguro ? "Sí, quitar" : "Quitar"; onToque: { if (!seguro) { seguro = true; return } seguro = false; app.manda(["quita", f.modelData.id], "Quitando " + f.modelData.nombre) } }
                Boton { visible: !q.seguro; enabled: h.libre; dice: "Abrir"; fuerte: true; onToque: app.manda(["abre", f.modelData.id], "Abriendo " + f.modelData.nombre) } } }
            Boton { Layout.bottomMargin: 12; Layout.topMargin: 4; enabled: h.libre; dice: "Instalar un APK"; onToque: elige.open() } }
        derecha: [
            Tarjeta { titulo: "Cómo se abren"
                FilaMenu { linea: false; dice: "Las apps"; opciones: [{ id: "celular", dice: "En un celular" }, { id: "ventanas", dice: "Cada una en su ventana" }]; elegida: h.d.forma || "celular"; onElige: v => app.manda(["forma", v], "Un momento") } },
            Tarjeta { visible: !!h.d.a_medias; titulo: "Quedó a medias"
                Fila { linea: false; dice: "El cambio de Android no terminó"; abajo: "Vuelve a como estaba. No borra tus apps"; Boton { dice: "Arreglar Android"; fuerte: true; enabled: app.paso === ""; onToque: app.raiz(["nvidia", "no"], "Arreglando Android") } } },
            Tarjeta { visible: !!h.d.solo_nvidia || !!h.d.nvidia; titulo: "Tu gráfica NVIDIA"
                FilaSi { linea: false; dice: "Que Android la use"; abajo: "Para jugar. Baja 265 MB"; enabled: h.libre; puesto: !!h.d.nvidia; onCambia: v => app.raiz(["nvidia", v ? "si" : "no"], v ? "Preparando tu NVIDIA" : "Volviendo al Android de antes") }
                Fila { visible: !!h.d.nvidia_cambio; dice: "Probarla otra vez"; abajo: "Cambió el controlador o el núcleo"; Boton { dice: "Probar"; fuerte: true; enabled: h.libre; onToque: app.raiz(["nvidia", "otra"], "Probándola otra vez") } }
                Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Instala waydroid-nvidia, un programa libre de otro autor. Prueba tu gráfica y, si no va, deja todo como estaba." } },
            Tarjeta { titulo: "Más compatible"
                FilaSi { linea: false; dice: "Apps para ARM"; abajo: "Baja 15 MB. La mayoría de los juegos lo piden"; enabled: h.libre; puesto: !!h.d.arm; onCambia: v => app.raiz(["arm", v ? "si" : "no"], v ? "Preparando lo de ARM" : "Quitando lo de ARM") }
                FilaSi { dice: "Google Play"; abajo: "Baja cerca de 1 GB desde Waydroid"; enabled: h.libre; puesto: !!h.d.google; onCambia: v => app.raiz(["google", v ? "si" : "no"], v ? "Preparando Google Play" : "Volviendo al Android sin Google") }
                Fila { visible: !!h.d.google; dice: app.codigo ? "Copiar el número y registrar" : "Registrar este equipo en Google"; abajo: app.codigo || "Google lo pide una vez para dejarte entrar"; flecha: true; onToque: { if (!app.codigo) { app.raiz(["codigo"], "Buscando el número"); return } sis.ponTexto(app.codigo); Qt.openUrlExternally("https://www.google.com/android/uncertified") } } },
            Tarjeta { visible: !h.d.a_medias; titulo: "Si no abre o se queda cargando"
                Fila { linea: false; dice: "Arreglar Android"; abajo: "Lo apaga y repara lo que le falte. No borra tus apps"; Boton { dice: "Arreglar"; enabled: h.libre; onToque: app.raiz(["arregla"], "Arreglando Android") } } },
            Tarjeta { titulo: "Antes de jugar"
                Fila { linea: false; dice: "Gráfica que usa Android"; valor: h.d.nvidia ? "NVIDIA" : h.d.grafica || "Ninguna" }
                Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Free Fire y otros juegos con antitrampas pueden cerrarse o bloquear la cuenta fuera de un celular. No entres con tu cuenta principal." } } ] }
}
