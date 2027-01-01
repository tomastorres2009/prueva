import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property date ahora: new Date(); property bool sola: true; property string zona: ""; property var zonas: []; property bool eligeZona: false; property string nota: ""; property string yendo: ""; property string espera: ""
    property bool h24: String(sis.lee(sis.casa() + "/.config/ondarc", "Hora", "h24", false)) === "true"
    property string idioma: String(sis.lee("plasma-localerc", "Formats", "LANG", "")).split(".")[0] || Qt.locale().name
    readonly property var idiomas: [["es_CO", "Español (Colombia)"], ["es_MX", "Español (México)"], ["es_AR", "Español (Argentina)"], ["es_PE", "Español (Perú)"], ["es_CL", "Español (Chile)"], ["es_VE", "Español (Venezuela)"], ["es_EC", "Español (Ecuador)"], ["es_ES", "Español (España)"], ["en_US", "Inglés (Estados Unidos)"], ["en_GB", "Inglés (Reino Unido)"], ["pt_BR", "Portugués (Brasil)"], ["fr_FR", "Francés"], ["de_DE", "Alemán"], ["it_IT", "Italiano"]].map(x => ({ id: x[0], dice: x[1] }))
    function lee() { sis.corre("timedatectl show -p Timezone -p NTP", t => { h.zona = (t.match(/Timezone=(\S+)/) || ["", ""])[1]; h.sola = /NTP=yes/.test(t) }) }
    function raiz(que, dato) { nota = ""; yendo = que; sis.sigue("raiz", ["pkexec", "/usr/lib/onda/raiz.py", que, dato]) }
    function linda(z) { return z.split("/").slice(1).join(", ").replace(/_/g, " ") || z }
    Component.onCompleted: { lee(); sis.corre("grep -v '^#' /usr/share/zoneinfo/zone.tab | cut -f3 | sort", t => h.zonas = t.split("\n").filter(z => z.indexOf("/") > 0)) }
    Timer { interval: 1000; running: h.visible; repeat: true; onTriggered: h.ahora = new Date() }
    Connections { target: sis; function onTermino(id, c) { if (id !== "raiz") return
        if (c !== 0) h.nota = c === 126 || c === 127 ? "No se cambió: faltó autorizarlo con la clave" : "El sistema no pudo cambiarlo"
        else if (h.yendo === "idioma") { sis.pon("plasma-localerc", "Formats", "LANG", h.espera + ".UTF-8"); sis.pon("plasma-localerc", "Translations", "LANGUAGE", h.espera.split("_")[0] === "es" ? "es:en" : h.espera.split("_")[0] + ":es:en"); h.idioma = h.espera; h.nota = "Listo. El idioma cambia la próxima vez que entres. Las apps de Onda siguen en español" }
        else if (h.yendo === "zona") h.eligeZona = false
        h.yendo = ""; h.lee() } }
    component Formato: FilaMenu { property string clave; property var ejemplo; property string v: String(sis.lee("plasma-localerc", "Formats", clave, h.idioma)).split(".")[0]; elegida: v; valor: ejemplo(v); opciones: h.idiomas.map(x => ({ id: x.id, dice: ejemplo(x.id) + "   " + x.dice })); onElige: x => { v = x; sis.pon("plasma-localerc", "Formats", clave, x + ".UTF-8"); h.nota = "Listo. Las apps lo toman la próxima vez que entres" } }
    arriba: [
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 104; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Letra { id: gr; x: 22; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 48; font.weight: Font.DemiBold; text: Qt.formatTime(h.ahora, h.h24 ? "HH:mm" : "h:mm") }
            Column { anchors { left: gr.right; leftMargin: 20; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { text: { const t = h.ahora.toLocaleDateString(Qt.locale(), "dddd, d 'de' MMMM 'de' yyyy"); return t.charAt(0).toUpperCase() + t.slice(1) } font.pixelSize: 17 }
                Letra { text: h.zona ? "Hora de " + h.linda(h.zona) : ""; font.pixelSize: 14; opacity: 0.94 } } },
        Rectangle { visible: h.nota !== ""; Layout.fillWidth: true; implicitHeight: nn.implicitHeight + 20; radius: 14; color: "#33ffffff"; border.width: 1; border.color: "#40ffffff"; Letra { id: nn; x: 16; y: 10; width: parent.width - 32; wrapMode: Text.Wrap; text: h.nota; font.pixelSize: 14 } }
    ]
    izquierda: Tarjeta { titulo: "Fecha y hora"
        FilaSi { dice: "Ponerla sola por internet"; puesto: h.sola; onCambia: v => h.raiz("hora", v ? "si" : "no") }
        Pliegue { abierto: !h.sola
            RowLayout { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 10; spacing: 8
                Campo { id: fd; Layout.fillWidth: true; implicitHeight: 40; pista: "Día, mes y año" ; text: Qt.formatDate(new Date(), "dd/MM/yyyy") } Campo { id: fh; Layout.preferredWidth: 104; implicitHeight: 40; pista: "18:30"; text: Qt.formatTime(new Date(), "HH:mm") }
                Boton { readonly property var f: fd.text.match(/^\s*(\d{1,2})[\/. -](\d{1,2})[\/. -](\d{4})\s*$/); readonly property var ho: fh.text.match(/^\s*([01]?\d|2[0-3]):([0-5]\d)\s*$/); readonly property bool sirve: !!f && !!ho && Number(f[1]) >= 1 && Number(f[1]) <= new Date(f[3], f[2], 0).getDate() && Number(f[2]) >= 1 && Number(f[2]) <= 12
                    dice: h.yendo === "fecha" ? "Poniendo…" : "Poner"; fuerte: true; enabled: sirve && !h.yendo; onToque: h.raiz("fecha", f[3] + "-" + f[2].padStart(2, "0") + "-" + f[1].padStart(2, "0") + " " + ho[1].padStart(2, "0") + ":" + ho[2]) } } }
        FilaSi { dice: "Hora de 24 horas"; abajo: h.h24 ? "18:30" : "6:30 p. m."; puesto: h.h24; onCambia: v => { h.h24 = v; sis.ponOnda("Hora", "h24", v) } }
        Fila { dice: "Zona horaria"; abajo: h.linda(h.zona); Boton { dice: h.yendo === "zona" ? "Cambiando…" : h.eligeZona ? "Cancelar" : "Cambiar"; enabled: !h.yendo; onToque: { h.eligeZona = !h.eligeZona; bz.text = ""; if (h.eligeZona) bz.enfoca() } } }
        Pliegue { abierto: h.eligeZona
            Campo { id: bz; Layout.fillWidth: true; Layout.bottomMargin: 6; implicitHeight: 40; pista: "Busca tu ciudad" }
            Repeater { model: { const p = ventana.plano(bz.text.trim()); return (p ? h.zonas.filter(z => ventana.plano(z.replace(/_/g, " ")).indexOf(p) >= 0) : ["America/Bogota", "America/Mexico_City", "America/Lima", "America/Argentina/Buenos_Aires", "Europe/Madrid"]).slice(0, 6) }
                Fila { required property string modelData; dice: h.linda(modelData); valor: modelData === h.zona ? "Esta" : modelData.split("/")[0].replace("America", "América").replace("Europe", "Europa").replace("Africa", "África"); flecha: true; onToque: if (modelData !== h.zona) h.raiz("zona", modelData) } } } }
    derecha: Tarjeta { titulo: "Idioma y región"
        FilaMenu { dice: "Idioma"; abajo: "También cambia fechas y números"; valor: h.yendo === "idioma" ? "Preparando…" : (h.idiomas.find(x => x.id === h.idioma) || { dice: h.idioma }).dice; opciones: h.idiomas; elegida: h.idioma; onElige: v => { if (v !== h.idioma && !h.yendo) { h.espera = v; h.raiz("idioma", v) } } }
        Fila { dice: "Teclado"; valor: "Teclado y panel"; flecha: true; onToque: ventana.pagina = "teclado" }
        Formato { dice: "Números"; clave: "LC_NUMERIC"; ejemplo: l => (1234.5).toLocaleString(Qt.locale(l), "f", 1) }
        Formato { dice: "Moneda"; clave: "LC_MONETARY"; ejemplo: l => (1500).toLocaleCurrencyString(Qt.locale(l)) }
        Formato { dice: "Fechas"; clave: "LC_TIME"; ejemplo: l => new Date().toLocaleDateString(Qt.locale(l), Locale.ShortFormat) }
        FilaMenu { dice: "Medidas"; property string v: String(sis.lee("plasma-localerc", "Formats", "LC_MEASUREMENT", h.idioma + ".UTF-8")); elegida: /_(US|LR|MM)/.test(v) ? "en_US" : "metrico"; opciones: [{ id: "metrico", dice: "Metros y kilos" }, { id: "en_US", dice: "Pies y libras" }]; onElige: x => { v = (x === "en_US" ? "en_US" : h.idioma === "en_US" ? "es_CO" : h.idioma) + ".UTF-8"; sis.pon("plasma-localerc", "Formats", "LC_MEASUREMENT", v); h.nota = "Listo. Las apps lo toman la próxima vez que entres" } } }
}
