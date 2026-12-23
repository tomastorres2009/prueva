import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property string segura: ""
    component Quita: Fila { id: q; property string que; property bool hay
        visible: hay
        Boton { dice: app.andan[q.que] ? "Quitando…" : h.segura === q.que ? "¿Seguro?" : "Quitar"; fuerte: h.segura === q.que; enabled: !app.andan[q.que]; onToque: { if (h.segura === q.que) { h.segura = ""; app.cambia(q.que) } else h.segura = q.que } } }
    arriba: BNota {}
    izquierda: Tarjeta { titulo: "Quita lo que no uses"
        Quita { que: "quita-oficina"; hay: app.pc !== null && app.pc.oficina; dice: "LibreOffice"; abajo: "Documentos, hojas y presentaciones" }
        Quita { que: "quita-programar"; hay: app.pc !== null && app.pc.docker; dice: "Herramientas de programar"; abajo: "VS Code, Docker, Java" }
        Quita { que: "quita-firefox"; hay: app.pc !== null && app.pc.firefox; dice: "Firefox"; abajo: "Te queda Chrome" }
        Quita { que: "quita-voz"; hay: app.pc !== null && app.pc.voz; dice: "Voz de Esparki"; abajo: "Sigue funcionando por escrito" }
        Fila { dice: "Las demás apps"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "installed"]) } }
    derecha: Tarjeta { titulo: "Ahora mismo"
        Fila { dice: "Memoria en uso"; valor: app.pc ? (app.pc.memoria / 1000).toLocaleString(Qt.locale(), "f", 1) + " GB" : "…" }
        Fila { dice: "Qué ocupa el disco"; flecha: true; onToque: sis.abre(["filelight"]) }
        Fila { dice: "Qué abre al encender"; flecha: true; onToque: sis.abre(["onda-ajustes", "apps"]) } }
}
