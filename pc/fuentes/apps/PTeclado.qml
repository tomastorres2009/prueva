import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var panel: ({}); property string distribucion: ""
    Component.onCompleted: { panel = sis.tactil(); const l = String(sis.lee("kxkbrc", "Layout", "LayoutList", "")); const m = sis.archivo("/etc/default/keyboard").match(/XKBLAYOUT="?([a-z,]+)/); const d = (l || (m ? m[1] : "latam")).split(","); distribucion = d[0]; segunda = d[1] || "" }
    property string segunda: ""; readonly property var todas: [{ id: "latam", dice: "Español latino" }, { id: "es", dice: "Español de España" }, { id: "us", dice: "Inglés de Estados Unidos" }, { id: "gb", dice: "Inglés británico" }, { id: "br", dice: "Portugués de Brasil" }, { id: "fr", dice: "Francés" }, { id: "de", dice: "Alemán" }, { id: "it", dice: "Italiano" }]
    function guarda() { sis.pon("kxkbrc", "Layout", "Use", true); sis.pon("kxkbrc", "Layout", "LayoutList", distribucion + (segunda ? "," + segunda : "")); sis.pon("kxkbrc", "Layout", "VariantList", segunda ? "," : ""); sis.senal("/Layouts", "org.kde.keyboard", "reloadConfig") }
    function pon(k, v) { const p = Object.assign({}, panel); p[k] = v; panel = p; sis.ponTactil(p.ruta, k, v) }
    component Atajo: Fila { id: a; property string teclas
        Rectangle { implicitWidth: tt.implicitWidth + 20; implicitHeight: 28; radius: 9; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"; Letra { id: tt; anchors.centerIn: parent; text: a.teclas; font.pixelSize: 13; font.weight: Font.DemiBold } } }
    izquierda: Tarjeta { titulo: "Atajos"
        Atajo { dice: "Abrir el cajón"; teclas: "Windows" }
        Atajo { dice: "Buscar"; teclas: "Windows + S" }
        Atajo { dice: "Bloquear"; teclas: "Windows + L" }
        Atajo { dice: "Elegir qué capturar"; teclas: "Impr Pant, o Windows + Shift + S" }
        Atajo { dice: "Capturar toda la pantalla"; teclas: "Windows + Impr Pant" }
        Atajo { dice: "Grabar la pantalla, o parar"; teclas: "Windows + Alt + R" }
        Atajo { dice: "Pegar algo que copiaste antes"; teclas: "Windows + V" }
        Atajo { dice: "Recoger texto de la pantalla"; teclas: "Windows + Shift + T" }
        Atajo { dice: "Archivos"; teclas: "Windows + E" }
        Atajo { dice: "Tareas: ver y cerrar apps"; teclas: "Ctrl + Shift + Esc" }
        Atajo { dice: "Ver todas las ventanas"; teclas: "Windows + Tab" }
        Atajo { dice: "Repartir las ventanas"; teclas: "Windows + Alt + 0" }
        Atajo { dice: "Dividir en dos, tres o cuatro"; teclas: "Windows + Alt + 1 a 5" }
        Atajo { dice: "Elegir cómo dividir la pantalla"; teclas: "Windows + Z" }
        Atajo { dice: "Minimizar todo, y traerlo"; teclas: "Windows + M, y con Shift" }
        Atajo { dice: "Dejar solo esta ventana"; teclas: "Windows + Inicio" }
        Atajo { dice: "Abrir una app de la barra"; teclas: "Windows + 1 a 9" }
        Atajo { dice: "Otra ventana de esa app"; teclas: "Windows + Shift + 1 a 9" }
        Atajo { dice: "Filtro de color, para daltonismo"; teclas: "Windows + Ctrl + C" }
        Atajo { dice: "Destrabar la pantalla"; teclas: "Windows + Ctrl + Shift + B" }
        Atajo { dice: "Ventana con una mano"; teclas: "Windows + Shift + Z" }
        Atajo { dice: "Ventana flotante pequeña"; teclas: "Windows + Shift + P" }
        Atajo { dice: "Leer en voz alta lo marcado"; teclas: "Windows + Shift + L" }
        Atajo { dice: "Dictar en cualquier caja"; teclas: "Windows + H" }
        Atajo { dice: "Subtítulos en vivo"; teclas: "Windows + Ctrl + L" }
        Atajo { dice: "Cambiar de ventana"; teclas: "Alt + Tab" }
        Fila { dice: "Cambiar o crear atajos"; flecha: true; onToque: ventana.pagina = "atajos" } }
    derecha: [
        Tarjeta { titulo: "División de pantalla"
            FilaSi { dice: "Repartir ventanas al arrastrar"; abajo: "Lleva una ventana hacia arriba y suéltala en un cuadro"; puesto: String(sis.lee("kwinrc", "Plugins", "onda-divisionEnabled", true)) === "true"; onCambia: v => { puesto = v; sis.pon("kwinrc", "Plugins", "onda-divisionEnabled", v); sis.kwin() } } },
        Tarjeta { titulo: "Ventanas"
            FilaSi { dice: "Recordar el lugar de cada programa"; abajo: "Abre donde lo dejaste, y del mismo tamaño"; puesto: String(sis.lee("kwinrc", "Script-onda-lugar", "Recuerda", true)) === "true"; onCambia: v => { puesto = v; sis.pon("kwinrc", "Script-onda-lugar", "Recuerda", v); sis.kwin() } } },
        Tarjeta { titulo: "Ventana con una mano"
            FilaMenu { dice: "Esquina para jalar"; property string cual: String(sis.lee("kwinrc", "Script-onda-mano", "Mano", "derecha")); elegida: cual; opciones: [{ id: "derecha", dice: "Derecha" }, { id: "izquierda", dice: "Izquierda" }]
                onElige: v => { cual = v; sis.pon("kwinrc", "Script-onda-mano", "Mano", v); sis.kwin() } }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "Jala la esquina para agrandar o achicar. Déjala apretada para mover la ventana, y empújala al borde para guardarla en una burbuja. Doble toque: vuelve a como estaba." } },
        Tarjeta { titulo: "Panel táctil"
            Letra { visible: !h.panel.ruta; Layout.fillWidth: true; Layout.bottomMargin: 12; text: "No veo un panel táctil en esta PC"; font.pixelSize: 14; opacity: 0.94 }
            FilaSi { visible: !!h.panel.ruta; dice: "Tocar para hacer clic"; puesto: !!h.panel.tapToClick; onCambia: v => h.pon("tapToClick", v) }
            Fila { visible: !!h.panel.ruta; dice: "Velocidad"; Deslizador { dice: "Velocidad del panel"; valor: (Number(h.panel.pointerAcceleration || 0) + 1) / 2; onSuelta: v => h.pon("pointerAcceleration", v * 2 - 1) } }
            FilaSi { visible: !!h.panel.ruta; dice: "Desplazar al revés"; abajo: "Como en el celular"; puesto: !!h.panel.naturalScroll; onCambia: v => h.pon("naturalScroll", v) }
            FilaSi { visible: !!h.panel.ruta; dice: "Apagar mientras escribes"; puesto: !!h.panel.disableWhileTyping; onCambia: v => h.pon("disableWhileTyping", v) }
            Fila { dice: "Gestos con tres y cuatro dedos"; flecha: true; onToque: ventana.pagina = "gestos" }
            Fila { dice: "Ratón"; flecha: true; onToque: ventana.pagina = "puntero" } },
        Tarjeta { titulo: "Teclado"
            FilaMenu { dice: "Distribución"; elegida: h.distribucion; opciones: h.todas; onElige: v => { h.distribucion = v; if (h.segunda === v) h.segunda = ""; h.guarda() } }
            Fila { dice: "Idioma y región"; flecha: true; onToque: ventana.pagina = "fecha" }
            FilaMenu { dice: "Segunda distribución"; abajo: "Cambias con Windows + Espacio"; elegida: h.segunda; opciones: [{ id: "", dice: "Ninguna" }].concat(h.todas.filter(x => x.id !== h.distribucion)); onElige: v => { h.segunda = v; h.guarda() } }
            FilaMenu { dice: "Bloq Mayús"; property string v: String(sis.lee("kxkbrc", "Layout", "Options", "")); elegida: (v.match(/caps:[a-z]+|ctrl:nocaps/) || [""])[0]; opciones: [{ id: "", dice: "Como siempre" }, { id: "ctrl:nocaps", dice: "Que sea otro Ctrl" }, { id: "caps:escape", dice: "Que sea Esc" }, { id: "caps:none", dice: "Que no haga nada" }]; onElige: x => { v = x; sis.pon("kxkbrc", "Layout", "ResetOldOptions", true); sis.pon("kxkbrc", "Layout", "Options", x); sis.senal("/Layouts", "org.kde.keyboard", "reloadConfig") } }
            FilaMenu { dice: "Números del costado al encender"; property string v: String(sis.lee("kcminputrc", "Keyboard", "NumLock", 0)); elegida: v; opciones: [{ id: "0", dice: "Encendidos" }, { id: "1", dice: "Apagados" }, { id: "2", dice: "Como los dejé" }]; onElige: x => { v = x; sis.pon("kcminputrc", "Keyboard", "NumLock", Number(x)) } }
            Fila { dice: "Espera al dejar apretado"; Deslizador { dice: "Espera al dejar apretado"; valor: (Number(sis.lee("kcminputrc", "Keyboard", "RepeatDelay", 600)) - 150) / 850; onSuelta: v => sis.pon("kcminputrc", "Keyboard", "RepeatDelay", Math.round(150 + v * 850)) } }
            Fila { dice: "Rapidez al repetir"; Deslizador { dice: "Rapidez al repetir"; valor: (Number(sis.lee("kcminputrc", "Keyboard", "RepeatRate", 25)) - 5) / 55; onSuelta: v => sis.pon("kcminputrc", "Keyboard", "RepeatRate", Math.round(5 + v * 55)) } } }
    ]
}
