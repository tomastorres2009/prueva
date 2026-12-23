import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property string espacio: "…"; property string tienda: "…"
    Component.onCompleted: { sis.corre("df -h --output=avail / | tail -1 | tr -d ' '", t => h.espacio = t.replace(/G$/, " GB").replace(/M$/, " MB") + " libres"); sis.corre("flatpak list --app 2>/dev/null | wc -l", t => h.tienda = t + (t === "1" ? " app" : " apps")) }
    component Con: Fila { id: c; property string tipo; flecha: true
        Component.onCompleted: sis.corre("f=$(xdg-mime query default " + tipo + "); for d in ~/.local/share/applications /usr/local/share/applications /usr/share/applications /var/lib/flatpak/exports/share/applications; do [ -f \"$d/$f\" ] && { grep -m1 '^Name=' \"$d/$f\" | cut -d= -f2; break; }; done", t => c.valor = t || "Elegir")
        onToque: ventana.abreKde("kcm_componentchooser") }
    component Inicio: FilaSi { property string app; property string de: "/usr/share/applications/" + app; readonly property string va: sis.casa() + "/.config/autostart/" + app
        visible: sis.existe(de); puesto: sis.existe(va); onCambia: v => { if (v) sis.copia(de, va); else sis.quitaInicio(app); puesto = sis.existe(va) } }
    izquierda: [
        Tarjeta { titulo: "Abrir siempre con"
            Con { dice: "Páginas web"; tipo: "x-scheme-handler/https" }
            Con { dice: "Videos"; tipo: "video/mp4" }
            Con { dice: "Música"; tipo: "audio/mpeg" }
            Con { dice: "Fotos"; tipo: "image/jpeg" }
            Con { dice: "Documentos PDF"; tipo: "application/pdf" } }
    ]
    derecha: [
        Tarjeta { titulo: "Al encender"
            Inicio { dice: "Frecuencia"; app: "onda-frecuencia.desktop" }
            Inicio { dice: "WhatsApp"; app: "onda-whatsapp.desktop" }
            Inicio { dice: "Steam"; app: "steam.desktop" }
            Fila { dice: "Elegir otras"; flecha: true; onToque: ventana.abreKde("kcm_autostart") } },
        Tarjeta { titulo: "Instaladas"
            Fila { dice: "Desde la Tienda"; valor: h.tienda; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "installed"]) }
            Fila { dice: "Espacio en el disco"; valor: h.espacio; flecha: true; onToque: sis.abre(["dolphin", "/"]) } }
    ]
}
