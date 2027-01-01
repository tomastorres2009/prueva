import QtQuick
import QtQuick.Layouts
import org.kde.private.kquickcontrols as Teclas
// Cada atajo con su boton: se toca, se aprieta la combinacion nueva y queda. Si era de otra cosa, lo dice.
Hoja { id: h
    property string graba: ""; property string dijo: ""; property string app: ""
    Pide { id: p; que: "atajos" }
    function clave(x) { return x.parte + "|" + x.accion }
    readonly property var nombres: ({ 0x01000000: "Esc", 0x01000001: "Tab", 0x01000003: "Retroceso", 0x01000004: "Enter", 0x01000005: "Enter", 0x01000006: "Insert", 0x01000007: "Supr", 0x01000008: "Pausa", 0x01000009: "Impr Pant", 0x01000010: "Inicio", 0x01000011: "Fin", 0x01000012: "←", 0x01000013: "↑", 0x01000014: "→", 0x01000015: "↓", 0x01000016: "Re Pág", 0x01000017: "Av Pág", 0x01000022: "Windows", 0x01000055: "Menú", 0x01000070: "Bajar volumen", 0x01000071: "Silencio", 0x01000072: "Subir volumen", 0x01000080: "Reproducir", 0x01000081: "Detener", 0x01000082: "Anterior", 0x01000083: "Siguiente", 0x010000b2: "Bajar brillo", 0x010000b3: "Subir brillo", 0x20: "Espacio" })
    function texto(n) { const l = []; if (n & 0x10000000) l.push("Windows"); if (n & 0x04000000) l.push("Ctrl"); if (n & 0x08000000) l.push("Alt"); if (n & 0x02000000) l.push("Shift"); const k = n & 0x01ffffff; if (k >= 0x01000030 && k <= 0x01000052) l.push("F" + (k - 0x0100002f)); else l.push(nombres[k] || (k < 0x01000000 ? String.fromCodePoint(k) : "Tecla especial")); return l.join(" + ") }
    readonly property var ven: { if (!p.d) return []; const t = ventana.plano(bu.text.trim()); return p.d.l.filter(x => !t || ventana.plano(x.dice + " " + x.tiene.map(texto).join(" ")).indexOf(t) >= 0).slice(0, t ? 60 : 300) }
    Teclas.KeySequenceHelper { id: oye; window: ventana; multiKeyShortcutsAllowed: false; modifierlessAllowed: true
        onGotKeySequence: s => { const t = oye.keySequenceNativeText(s), g = h.graba; h.graba = ""; if (!t) return; if (g === "nuevo") p.manda(["abre", h.app, t], "", h.cuenta); else { const i = g.indexOf("|"); p.manda(["pon", g.slice(0, i), g.slice(i + 1), t], "", h.cuenta) } } }
    function cuenta(ok) { if (!ok) return; app = ""; dijo = p.d.solto ? "Listo. Esa combinación ya no la usa: " + p.d.solto : "Listo" }
    function empieza(g) { if (oye.isRecording) oye.cancelRecording(); if (graba === g) { graba = ""; return } dijo = ""; graba = g; oye.startRecording() }
    Component.onDestruction: if (oye.isRecording) oye.cancelRecording()
    arriba: [ Dicho { texto: p.error || h.dijo; bien: !p.error },
        Campo { id: bu; Layout.fillWidth: true; implicitHeight: 42; pista: "Buscar por lo que hace o por sus teclas" },
        Tarjeta { titulo: "Abrir una app con tus teclas"
            FilaMenu { linea: false; dice: "App"; opciones: p.d ? p.d.apps : []; elegida: h.app; valor: h.app ? (p.d.apps.find(x => x.id === h.app) || {}).dice || "" : "Elegir"; onElige: v => h.app = v }
            Fila { visible: h.app !== ""; dice: "Teclas"; abajo: h.graba === "nuevo" ? "Aprieta la combinación" : ""; Boton { dice: h.graba === "nuevo" ? "Cancelar" : "Grabar"; fuerte: h.graba !== "nuevo"; onToque: h.empieza("nuevo") } } },
        Tarjeta { titulo: p.d ? "Todos los atajos" : "Leyendo tus atajos…"
            Repeater { model: h.ven
                Fila { id: f; required property var modelData; required property int index; linea: index > 0; readonly property bool oyendo: h.graba === h.clave(modelData); readonly property bool igual: JSON.stringify(modelData.tiene) === JSON.stringify(modelData.fabrica)
                    dice: modelData.dice; abajo: oyendo ? "Aprieta la combinación nueva" : ""
                    Botoncito { visible: !f.igual && !f.oyendo && f.modelData.fabrica.length > 0; glifo: "vuelta"; dice: "Como venía"; onToque: p.manda(["fabrica", f.modelData.parte, f.modelData.accion], "", h.cuenta) }
                    Botoncito { visible: f.modelData.tiene.length > 0 && !f.oyendo; glifo: "x"; dice: "Quitar el atajo"; onToque: p.manda(["pon", f.modelData.parte, f.modelData.accion, ""], "", h.cuenta) }
                    Boton { dice: f.oyendo ? "Cancelar" : f.modelData.tiene.map(h.texto).join("  o  ") || "Ponerle uno"; enabled: !p.yendo; fuerte: f.oyendo; onToque: h.empieza(h.clave(f.modelData)) } } } } ]
}
