import QtQuick
import QtQuick.Layouts
Hoja { id: h
    readonly property var p: app.pc || ({ modelo: "", cpu: "", gpu: "", nvidia: false, driver: "", wifi: false, bt: false, codecs: false, juegos32: false, flathub: false, nucleo: "" })
    property var malos: []; Component.onCompleted: sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/revisa.py"], t => { try { h.malos = JSON.parse(t).l.filter(x => !x.bien) } catch (e) { } })
    component Listo: Item { property string dice; property string valor; property bool bien: true; Layout.fillWidth: true; implicitHeight: 40
        Rectangle { width: parent.width; height: 1; color: "#1cffffff" }
        Rectangle { id: b; width: 22; height: 22; radius: 11; anchors.verticalCenter: parent.verticalCenter; color: app.pc === null ? "#40ffffff" : parent.bien ? "#1f8a66" : "#6c6a7c"; Glifo { anchors.centerIn: parent; nombre: parent.parent.bien ? "si" : "mini"; tam: 13; grosor: 3; visible: app.pc !== null } }
        Letra { anchors { left: b.right; leftMargin: 12; verticalCenter: parent.verticalCenter } text: parent.dice }
        Letra { anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: Math.min(implicitWidth, parent.width * 0.55); text: app.pc === null ? "Mirando…" : parent.valor; font.pixelSize: 14; opacity: 0.94 } }
    arriba: ColumnLayout { spacing: 12
    Rectangle { Layout.fillWidth: true; implicitHeight: 116; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Image { id: im; x: 24; width: 68; height: 68; anchors.verticalCenter: parent.verticalCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda.svg"; sourceSize: Qt.size(160, 160) }
        Column { anchors { left: im.right; leftMargin: 20; right: ir.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; text: h.malos.length ? "Tu PC está casi lista" : "Tu PC está lista"; font.pixelSize: 25; font.weight: Font.DemiBold }
            Letra { width: parent.width; text: h.p.modelo || "Los drivers y los códecs ya vienen puestos"; font.pixelSize: 14; opacity: 0.94 } }
        Boton { id: ir; anchors { right: parent.right; rightMargin: 22; verticalCenter: parent.verticalCenter } dice: "Preparar mis juegos"; fuerte: true; onToque: app.vaA("juegos") } }
        // Sus dueños no dejan incluirlos en la descarga: se ponen con un toque, desde su sitio oficial
        BNota {}
        RowLayout { spacing: 12; visible: h.faltaban; Layout.fillWidth: true
            Tienda1 { dice: "Chrome"; sub: "Navegador de Google"; glifo: "globo"; tono: "#3f77a6"; oficial: "chrome"; esta: { app.pc; return sis.existe("/usr/bin/google-chrome-stable") } abre: ["google-chrome-stable"] }
            Tienda1 { dice: "Claude"; sub: "Asistente de Anthropic"; glifo: "estrella"; tono: "#c0603f"; oficial: "claude"; esta: { app.pc; return sis.existe("/usr/bin/claude-desktop") } abre: ["claude-desktop"] }
            Tienda1 { dice: "VS Code"; sub: "Programar"; glifo: "codigo"; tono: "#2370a0"; oficial: "code"; esta: { app.pc; return sis.existe("/usr/bin/code") } abre: ["code"] } } }
    property bool faltaban: !["google-chrome-stable", "claude-desktop", "code"].every(x => sis.existe("/usr/bin/" + x))      // se mira una vez: al instalar uno, la fila no se esconde
    izquierda: Tarjeta { titulo: "Reconocí tu equipo"
        Listo { dice: "Gráfica"; valor: h.p.nvidia ? (h.p.driver ? "NVIDIA, driver " + h.p.driver : "NVIDIA sin driver activo") : h.p.gpu.split("|")[0] || "Básica"; bien: !h.p.nvidia || h.p.driver !== "" }
        Listo { dice: "Wifi"; valor: h.p.wifi ? "Funcionando" : "No encontré antena"; bien: h.p.wifi }
        Listo { dice: "Bluetooth"; valor: h.p.bt ? "Funcionando" : "No encontré antena"; bien: h.p.bt }
        Listo { dice: "Núcleo"; valor: h.p.nucleo.split("+")[0] }
        Fila { dice: h.malos.length ? "Por revisar: " + h.malos.slice(0, 3).map(x => x.dice.toLowerCase()).join(", ") : "Todas las partes"; valor: h.malos.length ? "" : "Mi equipo"; flecha: true; onToque: app.vaA("equipo") } }
    derecha: Tarjeta { titulo: "Ya viene puesto"
        Listo { dice: "Video y música"; valor: "Todos los formatos comunes"; bien: h.p.codecs }
        Listo { dice: "Juegos de Windows"; valor: "Steam, Lutris y Wine"; bien: h.p.juegos32 }
        Listo { dice: "Apps recientes"; valor: "Flathub activo"; bien: h.p.flathub }
        Listo { dice: "Antivirus"; valor: "Defensa"; bien: sis.existe("/usr/bin/onda-defensa") } }
}
