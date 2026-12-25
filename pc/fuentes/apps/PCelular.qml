import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: ({}); property string error: ""; property string yendo: ""
    function manda(a, k) { yendo = k || ""; if (k) error = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/celcam.py"].concat(a), t => { if (k) h.yendo = ""; try { const r = JSON.parse(t); if (r.error) h.error = r.error; else h.d = r } catch (e) { } }) }
    Component.onCompleted: manda(["estado"]); Timer { interval: 3000; repeat: true; running: ventana.visible && h.yendo === ""; onTriggered: h.manda(["estado"]) }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 96; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 54; glifo: "celular"; tono: h.d.permiso ? "#1f8a66" : "#6c6a7c"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 20; font.weight: Font.DemiBold; text: h.d.permiso ? h.d.nombre : h.d.hay ? "Falta aceptar en el celular" : "Conecta tu celular por cable" }
            Letra { width: parent.width; font.pixelSize: 14; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.d.permiso ? "Conectado por cable" : h.d.hay ? "Toca «Permitir» en su pantalla" : "Con la depuración USB encendida. Abajo está cómo") } } }
    izquierda: Tarjeta { titulo: "Usarlo en la PC"
        Fila { linea: false; dice: "Ver y manejar su pantalla"; Boton { dice: "Abrir"; enabled: !!h.d.permiso; onToque: h.manda(["pantalla"], "p") } }
        Fila { dice: "Como cámara"; abajo: h.d.camara ? "Elige «Cámara del celular» en la llamada" : "Para llamadas y videos"; Row { spacing: 6; Boton { visible: !h.d.camara; dice: "Trasera"; enabled: !!h.d.permiso && h.yendo === ""; onToque: h.manda(["camara", "atras"], "c") } Boton { fuerte: !h.d.camara; dice: h.yendo === "c" ? "Un momento" : h.d.camara ? "Apagar" : "Frontal"; enabled: !!h.d.permiso && h.yendo === ""; onToque: h.manda(h.d.camara ? ["para", "camara"] : ["camara", "frente"], "c") } } }
        Fila { dice: "Como micrófono"; abajo: h.d.micro ? "Elige «Micrófono del celular»" : "Se oye mejor que el de la notebook"; Boton { fuerte: !h.d.micro; dice: h.yendo === "m" ? "Un momento" : h.d.micro ? "Apagar" : "Usar"; enabled: !!h.d.permiso && h.yendo === ""; onToque: h.manda(h.d.micro ? ["para", "micro"] : ["micro"], "m") } }
        Fila { dice: "Avisos, archivos y portapapeles"; abajo: "Por el wifi, sin cable"; flecha: true; onToque: ventana.pagina = "red" } }
    derecha: Tarjeta { titulo: "Encender la depuración USB"
        Fila { linea: false; dice: "1. Ajustes del celular, Acerca del teléfono"; abajo: "Toca siete veces «Número de compilación»" } Fila { dice: "2. Sistema, Opciones para desarrolladores"; abajo: "Enciende «Depuración USB»" } Fila { dice: "3. Conecta el cable y toca «Permitir»"; abajo: "Apágala cuando no la uses" } Fila { dice: "La cámara pide Android 12"; abajo: "Y el micrófono, Android 11" } }
}
