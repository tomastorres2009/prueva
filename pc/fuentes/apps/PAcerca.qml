import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var d: ({}); property bool yendo: false; property string espera: ""; property string notaN: ""
    Connections { target: sis; function onTermino(id, c) { if (id !== "nombrepc") return; h.yendo = false; if (c === 0) { const o = Object.assign({}, h.d); o.nom = h.espera; h.d = o; h.notaN = "Listo. Tu wifi puede tardar en mostrarlo" } else h.notaN = c === 126 || c === 127 ? "No se cambió: faltó la clave" : "Usa letras o números" } }
    Component.onCompleted: sis.corre(". /etc/os-release; echo \"ver ${VERSION%% *}\"; echo \"mod $(cat /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name 2>/dev/null | paste -sd' ' | sed 's/\\([^ _]*\\)_\\1$/\\1/')\"; echo \"cpu $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | sed 's/^ //')\"; echo \"gpu $(lspci 2>/dev/null | grep -E 'VGA|3D' | sed 's/.*: //; s/ (rev.*//; s/.*\\[\\(.*\\)\\].*/\\1/' | paste -sd'+' | sed 's/+/ y /g')\"; echo \"mem $(awk '/MemTotal/{printf \"%.0f GB\",$2/1000000}' /proc/meminfo)\"; echo \"dis $(lsblk -dnbo SIZE,TYPE | awk '$2==\"disk\"{s+=$1}END{printf \"%.0f GB\",s/1e9}')\"; echo \"nuc $(uname -r)\"; echo \"nom $(n=$(hostnamectl --pretty 2>/dev/null); echo ${n:-$(hostname)})\"",
        t => { const o = {}; t.split("\n").forEach(l => o[l.slice(0, 3)] = l.slice(4)); h.d = o })
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 104; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Image { id: lo; x: 18; width: 70; height: 70; sourceSize: Qt.size(140, 140); source: "file:///usr/share/icons/hicolor/scalable/apps/onda.svg"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { text: "Onda " + (h.d.ver || ""); font.pixelSize: 26; font.weight: Font.DemiBold }
            Letra { text: "Creado por Tomás Torres. Basado en Debian."; font.pixelSize: 14; opacity: 0.94 } } }
    izquierda: Tarjeta { titulo: "Tu equipo"
        Fila { dice: "Modelo"; valor: h.d.mod || "Sin datos" }
        Fila { dice: "Procesador"; valor: h.d.cpu || "Sin datos" }
        Fila { dice: "Gráfica"; valor: h.d.gpu || "Sin datos" }
        Fila { dice: "Memoria"; valor: h.d.mem || "Sin datos" }
        Fila { dice: "Disco"; valor: h.d.dis || "Sin datos" }
        Fila { dice: "Más detalles"; flecha: true; onToque: sis.abre(["kinfocenter"]) } }
    derecha: [
        Tarjeta { titulo: "Sistema"
            FilaTexto { dice: "Nombre de la PC"; abajo: h.notaN || "Así la ven el celular y tu wifi"; texto: h.d.nom || ""; largo: 40; pista: "La PC de Tomás"; ocupado: h.yendo; onGuarda: t => { h.notaN = ""; h.espera = t; h.yendo = true; sis.sigue("nombrepc", ["pkexec", "/usr/lib/onda/raiz.py", "nombre", t]) } }
            Fila { dice: "Núcleo"; valor: h.d.nuc || "" }
            Fila { dice: "Usuario"; valor: "Usuario y contraseña"; flecha: true; onToque: ventana.pagina = "cuenta" } },
        Tarjeta { titulo: "Ayuda"
            Fila { dice: "Novedades y reportar un error"; flecha: true; onToque: sis.abre(["onda-bienvenida", "proyecto"]) }
            Fila { dice: "Ajustes avanzados de KDE"; flecha: true; onToque: sis.abre(["systemsettings"]) } }
    ]
}
