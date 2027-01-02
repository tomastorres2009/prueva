import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property bool musica: si("musica"); property bool bateria: si("bateria"); property bool visibles: si("visible"); property string reposo: sis.lee("ondarc", "Isla", "reposo", "nada"); property real escala: Number(sis.lee("ondarc", "Isla", "escala", 1))
    function si(k) { return String(sis.lee("ondarc", "Isla", k, true)) === "true" }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 92; radius: 20; color: "#30000000"; clip: true
        Redonda { anchors.fill: parent; radio: 20; fuente: "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg" }
        Rectangle { anchors.centerIn: parent; width: (h.musica ? 300 : h.reposo === "nada" ? 62 : 156) * h.escala; height: 44 * h.escala; radius: height / 2; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"; opacity: h.visibles ? 1 : 0.25
            Behavior on width { SpringAnimation { spring: 4.2; damping: 0.34 } }
            Behavior on height { SpringAnimation { spring: 4.2; damping: 0.36 } }
            Row { anchors.centerIn: parent; spacing: 10; scale: h.escala
                Loseta { visible: h.musica; glifo: "musica"; tono: "#c23a58"; lado: 28; anchors.verticalCenter: parent.verticalCenter }
                Image { visible: !h.musica; width: 22; height: 22; anchors.verticalCenter: parent.verticalCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(66, 66) }
                Letra { visible: text !== ""; text: h.musica ? "Tu canción" : h.reposo === "hora" ? Qt.formatTime(new Date(), "h:mm ap").split(/\s/)[0] : h.reposo === "nada" ? "" : new Date().toLocaleString(Qt.locale(), "ddd d MMM").replace(/\./g, ""); anchors.verticalCenter: parent.verticalCenter } } } }
    izquierda: Tarjeta { titulo: "Qué puede mostrar"
        FilaSi { dice: "Mostrar la isla"; puesto: h.visibles; onCambia: v => { h.visibles = v; sis.ponOnda("Isla", "visible", v) } }
        FilaSi { dice: "Recogerse sobre las ventanas"; abajo: "Queda una raya arriba y baja al acercar el ratón"; puesto: String(sis.lee("ondarc", "Isla", "recoge", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Isla", "recoge", v) } }
        FilaSi { dice: "Música y video"; puesto: h.musica; onCambia: v => { h.musica = v; sis.ponOnda("Isla", "musica", v) } }
        FilaSi { dice: "Contestar mensajes"; abajo: "Llegan a la isla y respondes ahí mismo"; puesto: String(sis.lee("ondarc", "Isla", "mensajes", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Isla", "mensajes", v) } }
        FilaSi { dice: "Aparatos en 3D"; abajo: "Sube una tarjeta al conectar audífonos o controles"; puesto: String(sis.lee("ondarc", "Isla", "tarjeta", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Isla", "tarjeta", v) } }
        FilaSi { dice: "Cargador y batería"; abajo: "Al enchufar o desenchufar"; puesto: h.bateria; onCambia: v => { h.bateria = v; sis.ponOnda("Isla", "bateria", v) } } }
    derecha: Tarjeta { titulo: "Comportamiento"
        Fila { dice: "Tamaño"; Deslizador { dice: "Tamaño de la isla"; pasos: 6; valor: (h.escala - 0.85) / 0.45; onMueve: v => h.escala = 0.85 + v * 0.45; onSuelta: sis.ponOnda("Isla", "escala", h.escala) } }
        FilaMenu { dice: "Cuando no pasa nada"; opciones: [{ id: "nada", dice: "Solo la onda" }, { id: "hora", dice: "Muestra la hora" }, { id: "fecha", dice: "Muestra la fecha" }]; elegida: h.reposo; onElige: v => { h.reposo = v; sis.ponOnda("Isla", "reposo", v) } }
        Fila { dice: "Al tocarla"; valor: "Se agranda" } }
}
