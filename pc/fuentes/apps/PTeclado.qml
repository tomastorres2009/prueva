import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var panel: ({}); property string distribucion: ""
    Component.onCompleted: { panel = sis.tactil(); const l = String(sis.lee("kxkbrc", "Layout", "LayoutList", "")); const m = sis.archivo("/etc/default/keyboard").match(/XKBLAYOUT="?([a-z,]+)/); distribucion = (l || (m ? m[1] : "latam")).split(",")[0] }
    function pon(k, v) { const p = Object.assign({}, panel); p[k] = v; panel = p; sis.ponTactil(p.ruta, k, v) }
    component Atajo: Fila { id: a; property string teclas
        Rectangle { implicitWidth: tt.implicitWidth + 20; implicitHeight: 28; radius: 9; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"; Letra { id: tt; anchors.centerIn: parent; text: a.teclas; font.pixelSize: 13; font.weight: Font.DemiBold } } }
    izquierda: Tarjeta { titulo: "Atajos"
        Atajo { dice: "Abrir el cajón"; teclas: "Windows" }
        Atajo { dice: "Buscar"; teclas: "Alt + Espacio" }
        Atajo { dice: "Bloquear"; teclas: "Windows + L" }
        Atajo { dice: "Capturar un pedazo"; teclas: "Windows + Shift + S" }
        Atajo { dice: "Archivos"; teclas: "Windows + E" }
        Atajo { dice: "Ver todas las ventanas"; teclas: "Windows + W" }
        Atajo { dice: "Cambiar de ventana"; teclas: "Alt + Tab" }
        Fila { dice: "Cambiar o crear atajos"; flecha: true; onToque: ventana.abreKde("kcm_keys") } }
    derecha: [
        Tarjeta { titulo: "Panel táctil"
            Letra { visible: !h.panel.ruta; Layout.fillWidth: true; Layout.bottomMargin: 12; text: "No veo un panel táctil en esta PC"; font.pixelSize: 14; opacity: 0.85 }
            FilaSi { visible: !!h.panel.ruta; dice: "Tocar para hacer clic"; puesto: !!h.panel.tapToClick; onCambia: v => h.pon("tapToClick", v) }
            Fila { visible: !!h.panel.ruta; dice: "Velocidad"; Deslizador { dice: "Velocidad del panel"; valor: (Number(h.panel.pointerAcceleration || 0) + 1) / 2; onSuelta: v => h.pon("pointerAcceleration", v * 2 - 1) } }
            FilaSi { visible: !!h.panel.ruta; dice: "Desplazar al revés"; abajo: "Como en el celular"; puesto: !!h.panel.naturalScroll; onCambia: v => h.pon("naturalScroll", v) }
            FilaSi { visible: !!h.panel.ruta; dice: "Apagar mientras escribes"; puesto: !!h.panel.disableWhileTyping; onCambia: v => h.pon("disableWhileTyping", v) }
            Fila { dice: "Ratón"; flecha: true; onToque: ventana.abreKde("kcm_mouse") } },
        Tarjeta { titulo: "Teclado"
            FilaMenu { dice: "Distribución"; elegida: h.distribucion; opciones: [{ id: "latam", dice: "Español latino" }, { id: "es", dice: "Español de España" }, { id: "us", dice: "Inglés de Estados Unidos" }]
                onElige: v => { h.distribucion = v; sis.pon("kxkbrc", "Layout", "Use", true); sis.pon("kxkbrc", "Layout", "LayoutList", v); sis.pon("kxkbrc", "Layout", "VariantList", ""); sis.senal("/Layouts", "org.kde.keyboard", "reloadConfig") } }
            Fila { dice: "Idioma y región"; flecha: true; onToque: ventana.abreKde("kcm_regionandlang") }
            Fila { dice: "Más opciones del teclado"; flecha: true; onToque: ventana.abreKde("kcm_keyboard") } }
    ]
}
