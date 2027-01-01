import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    readonly property var fuentes: [["font", 0, "Onest", 400], ["menuFont", 0, "Onest", 400], ["toolBarFont", 0, "Onest", 400], ["smallestReadableFont", -2, "Onest", 400], ["fixed", 0, "JetBrains Mono", 400]]
    function tamano(n) { fuentes.forEach(f => sis.pon("kdeglobals", "General", f[0], f[2] + "," + (n + f[1]) + ",-1,5," + f[3] + ",0,0,0,0,0,0,0,0,0,0,1")); sis.senal("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", [1, 0]) }
    component Tecla: FilaSi { archivo: "kaccessrc"; grupo: "Keyboard"; onCambia: v => { sis.kwin(); if (v) sis.abre(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-ayudas", "kaccess"]) } }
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
            FilaMenu { id: fil; dice: "Filtro de color"; abajo: "Para daltonismo. Windows + Ctrl + C"; property bool si: String(sis.lee("kwinrc", "Plugins", "colorblindnesscorrectionEnabled", false)) === "true"; property string modo: String(sis.lee("kwinrc", "Effect-colorblindnesscorrection", "Mode", 0)); elegida: si ? modo : "no"
                opciones: [{ id: "no", dice: "Ninguno" }, { id: "0", dice: "Veo menos el rojo" }, { id: "1", dice: "Veo menos el verde" }, { id: "2", dice: "Veo menos el azul" }]
                onElige: v => { if (v === "no") { si = false; sis.efecto("colorblindnesscorrection", false); return } modo = v; si = true; sis.pon("kwinrc", "Effect-colorblindnesscorrection", "Mode", Number(v)); sis.efecto("colorblindnesscorrection", true); sis.afina("colorblindnesscorrection") } } }
    ]
    derecha: [
        Tarjeta { titulo: "Ratón y teclado"
            Fila { dice: "Puntero"; valor: "Tamaño y color"; flecha: true; onToque: ventana.pagina = "puntero" }
            Fila { dice: "Teclado en pantalla"; Boton { dice: "Mostrar"; onToque: sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/atajos.py", "teclado"]) } }
            FilaSi { dice: "Teclas de a una"; abajo: "Shift o Ctrl quedan apretadas"; puesto: String(sis.lee("kaccessrc", "Keyboard", "StickyKeys", false)) === "true"; onCambia: v => { puesto = v; sis.pon("kaccessrc", "Keyboard", "StickyKeys", v); sis.kwin(); if (v) sis.abre(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-ayudas", "kaccess"]) } }
            Tecla { dice: "Ignorar toques repetidos"; abajo: "Si tu mano tiembla y una tecla sale dos veces"; clave: "BounceKeys" }
            Tecla { dice: "Ratón con el teclado"; abajo: "Los números del costado mueven la flecha"; grupo: "Mouse"; clave: "MouseKeys" } },
        Tarjeta { titulo: "Más ayudas"
            Fila { linea: false; dice: "Leer en voz alta lo que marques"; abajo: "Marca un texto en cualquier app"; valor: "Windows + Shift + L" }
            Fila { dice: "Dictar en vez de escribir"; valor: "Windows + H" }
            Fila { dice: "Manejar la PC hablando"; abajo: "Di «Oye Esparki»"; flecha: true; onToque: sis.abre(["onda-esparki", "voz"]) }
            FilaSi { dice: "Pantallazo en vez de sonido"; abajo: "La pantalla parpadea cuando suena una alerta"; puesto: String(sis.lee("kaccessrc", "Bell", "VisibleBell", false)) === "true"; onCambia: v => { puesto = v; sis.pon("kaccessrc", "Bell", "VisibleBell", v); sis.kwin(); if (v) sis.abre(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-ayudas", "kaccess"]) } } }
    ]
}
