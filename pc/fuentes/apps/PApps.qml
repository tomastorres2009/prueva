import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property string espacio: "…"; property string tienda: "…"
    Component.onCompleted: { sis.corre("df -h --output=avail / | tail -1 | tr -d ' '", t => h.espacio = t.replace(/G$/, " GB").replace(/M$/, " MB") + " libres"); sis.corre("flatpak list --app 2>/dev/null | wc -l", t => h.tienda = t + (t === "1" ? " app" : " apps")) }
    function cambia(g, v) { uno.manda([g, v]) } Pide { id: uno; que: "programa"; solo: false; onHecho: r => pr.d = r }
    Pide { id: pr; que: "programas" } Pide { id: ini; que: "inicio" }
    arriba: Dicho { texto: uno.error || pr.error || ini.error }
    izquierda: Tarjeta { titulo: "Abrir siempre con"
        Repeater { model: pr.d ? pr.d.l.filter(x => x.opciones.length) : []; FilaMenu { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; opciones: modelData.opciones; elegida: modelData.es; onElige: v => { if (v !== modelData.es) h.cambia(modelData.id, v) } } } }
    derecha: [
        Tarjeta { titulo: "Al encender la PC"
            Letra { visible: !!ini.d && !ini.d.l.length; Layout.fillWidth: true; Layout.bottomMargin: 8; text: "No se abre ninguna app sola"; font.pixelSize: 14; opacity: 0.94 }
            Repeater { model: ini.d ? ini.d.l : []; FilaSi { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; puesto: modelData.si; onCambia: v => ini.manda([v ? "si" : "no", modelData.id]) } }
            FilaMenu { dice: "Agregar una app"; valor: "Elegir"; opciones: ini.d ? ini.d.otras : []; onElige: v => ini.manda(["si", v]) } },
        Tarjeta { titulo: "Instaladas"
            Fila { linea: false; dice: "Ver y quitar apps"; valor: h.tienda; flecha: true; onToque: ventana.pagina = "instaladas" }
            Fila { dice: "Espacio en el disco"; valor: h.espacio; flecha: true; onToque: ventana.pagina = "espacio" } }
    ]
}
