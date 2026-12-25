import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    readonly property var fuentes: [["font", 0, "Onest", 400], ["menuFont", 0, "Onest", 400], ["toolBarFont", 0, "Onest", 400], ["smallestReadableFont", -2, "Onest", 400], ["fixed", 0, "JetBrains Mono", 400]]
    function tamano(n) { fuentes.forEach(f => sis.pon("kdeglobals", "General", f[0], f[2] + "," + (n + f[1]) + ",-1,5," + f[3] + ",0,0,0,0,0,0,0,0,0,0,1")); sis.senal("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", [1, 0]) }
    izquierda: [
        Tarjeta { titulo: "Subtítulos en vivo"
            FilaSi { id: su; linea: false; dice: "Escribir lo que suene"; abajo: "Videos, clases y llamadas. Windows + Ctrl + L"; readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/subtitulos.py "; Component.onCompleted: sis.corre(py + "estado", t => { try { su.puesto = JSON.parse(t).si } catch (e) { } }); onCambia: v => { puesto = v; sis.corre(py + (v ? "prende" : "apaga")) } }
            FilaMenu { dice: "Idioma"; elegida: String(sis.lee("ondarc", "Subtitulos", "idioma", "es")); opciones: [{ id: "es", dice: "El inglés, en español" }, { id: "original", dice: "Como se oye" }]; onElige: v => { elegida = v; sis.pon("ondarc", "Subtitulos", "idioma", v); if (su.puesto) sis.corre(su.py + "apaga; sleep 1.5; " + su.py + "prende") } } },
        Tarjeta { titulo: "Ver"
            Fila { dice: "Letra de las apps"; abajo: "Se nota al volver a abrirlas"; Deslizador { dice: "Tamaño de la letra"; pasos: 6; valor: { const v = String(sis.lee("kdeglobals", "General", "font", "Onest,10")).split(","); return (Number(v[1] || 10) - 9) / 6 } onSuelta: v => h.tamano(Math.round(9 + v * 6)) } }
            Fila { dice: "Agrandar todo"; valor: "Escala de pantalla"; flecha: true; onToque: ventana.pagina = "pantalla" }
            Fila { dice: "Lupa"; valor: "Windows y +" }
            FilaSi { dice: "Más contraste"; abajo: "Quita la transparencia del vidrio"; puesto: !ventana.vidrio; onCambia: v => ventana.ponVidrio(!v) }
            FilaSi { dice: "Reducir movimiento"; abajo: "Ventanas y menús sin animación"; puesto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0
                onCambia: v => { puesto = v; ventana.quieto = v; sis.pon("kdeglobals", "KDE", "AnimationDurationFactor", v ? 0 : 1); sis.senal("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", [3, 0]); sis.kwin() } }
            Fila { dice: "Filtro de color"; valor: "Daltonismo"; flecha: true; onToque: ventana.abreKde("kcm_kwin_effects") } }
    ]
    derecha: [
        Tarjeta { titulo: "Ratón y teclado"
            FilaMenu { dice: "Tamaño del puntero"; elegida: String(sis.lee("kcminputrc", "Mouse", "cursorSize", 24)); opciones: [{ id: "24", dice: "Normal" }, { id: "36", dice: "Grande" }, { id: "48", dice: "Muy grande" }]
                onElige: v => { elegida = v; sis.abre(["plasma-apply-cursortheme", "breeze_cursors", "--size", v]) } }
            Fila { dice: "Teclado en pantalla"; flecha: true; onToque: ventana.abreKde("kcm_virtualkeyboard") }
            FilaSi { dice: "Teclas de a una"; abajo: "Shift o Ctrl quedan apretadas"; puesto: String(sis.lee("kaccessrc", "Keyboard", "StickyKeys", false)) === "true"; onCambia: v => { puesto = v; sis.pon("kaccessrc", "Keyboard", "StickyKeys", v); sis.kwin() } } },
        Tarjeta { titulo: "Más ayudas"
            Fila { dice: "Lector de pantalla y otras"; flecha: true; onToque: ventana.abreKde("kcm_access") } }
    ]
}
