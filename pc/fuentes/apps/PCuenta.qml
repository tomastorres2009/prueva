import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property string nombre: ""; property bool admin: false
    Component.onCompleted: { sis.corre("n=$(getent passwd $(id -un) | cut -d: -f5 | cut -d, -f1); echo \"${n:-$(id -un)}\"", t => h.nombre = t.charAt(0).toUpperCase() + t.slice(1)); sis.corre("id -nG | tr ' ' '\\n' | grep -qx sudo && echo si", t => h.admin = t === "si") }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 94; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Rectangle { id: cara; x: 18; width: 64; height: 64; radius: 32; color: ventana.acento; anchors.verticalCenter: parent.verticalCenter; Letra { anchors.centerIn: parent; text: h.nombre.charAt(0); font.pixelSize: 28; font.weight: Font.DemiBold } }
        Column { anchors { left: cara.right; leftMargin: 14; right: fo.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 2
            Letra { width: parent.width; text: h.nombre; font.pixelSize: 19; font.weight: Font.DemiBold }
            Letra { width: parent.width; text: h.admin ? "Administrador de esta PC" : "Usuario de esta PC"; font.pixelSize: 14; opacity: 0.85 } }
        Boton { id: fo; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: "Cambiar foto"; onToque: ventana.abreKde("kcm_users") } }
    izquierda: [
        Tarjeta { titulo: "Entrar"
            Fila { dice: "Cambiar contraseña"; flecha: true; onToque: ventana.abreKde("kcm_users") }
            Fila { dice: "Entrar sin contraseña"; abajo: "Cualquiera que prenda la PC podrá entrar"; flecha: true; onToque: ventana.abreKde("kcm_sddm") } },
        Tarjeta { titulo: "Otras personas"
            Fila { dice: "Agregar una persona"; flecha: true; onToque: ventana.abreKde("kcm_users") } }
    ]
    derecha: Tarjeta { titulo: "Copia de mis archivos"
        Fila { dice: "Copias a un disco externo"; abajo: "Guarda versiones de tus carpetas"; flecha: true; onToque: ventana.abreKde("kcm_kup") }
        Fila { dice: "Contraseñas guardadas"; flecha: true; onToque: sis.abre(["kwalletmanager5"]) } }
}
