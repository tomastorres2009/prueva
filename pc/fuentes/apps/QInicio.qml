import QtQuick
import QtQuick.Layouts
Item { id: h
    // De cuanto es cada unidad frente a la primera
    readonly property var medidas: ({
        largo: { dice: "Largo", l: [["m", "Metros", 1], ["cm", "Centímetros", 0.01], ["mm", "Milímetros", 0.001], ["km", "Kilómetros", 1000], ["in", "Pulgadas", 0.0254], ["ft", "Pies", 0.3048], ["mi", "Millas", 1609.344]] },
        peso: { dice: "Peso", l: [["kg", "Kilos", 1], ["g", "Gramos", 0.001], ["lb", "Libras (454 g)", 0.45359237], ["lbm", "Libras (500 g)", 0.5], ["oz", "Onzas", 0.028349523125], ["ar", "Arrobas (12,5 kg)", 12.5], ["t", "Toneladas", 1000]] },
        calor: { dice: "Temperatura", l: [["c", "Celsius", 1], ["f", "Fahrenheit", 1], ["k", "Kelvin", 1]] },
        liquido: { dice: "Volumen", l: [["l", "Litros", 1], ["ml", "Mililitros", 0.001], ["gal", "Galones", 3.785411784], ["cup", "Tazas", 0.2365882365], ["m3", "Metros cúbicos", 1000]] },
        area: { dice: "Área", l: [["m2", "Metros cuadrados", 1], ["ha", "Hectáreas", 10000], ["km2", "Kilómetros cuadrados", 1e6], ["fan", "Fanegadas", 6400], ["ft2", "Pies cuadrados", 0.09290304]] },
        rapidez: { dice: "Velocidad", l: [["kmh", "Km por hora", 1], ["ms", "Metros por segundo", 3.6], ["mph", "Millas por hora", 1.609344]] },
        datos: { dice: "Datos", l: [["mb", "Megabytes", 1], ["gb", "Gigabytes", 1000], ["tb", "Terabytes", 1e6], ["gib", "Gibibytes", 1073.741824], ["mbit", "Megabits", 0.125]] } })
    readonly property var nombres: ({ COP: "Pesos colombianos", USD: "Dólares", EUR: "Euros", MXN: "Pesos mexicanos", ARS: "Pesos argentinos", CLP: "Pesos chilenos", PEN: "Soles", BRL: "Reales", VES: "Bolívares", UYU: "Pesos uruguayos", BOB: "Bolivianos", PYG: "Guaraníes", GBP: "Libras esterlinas", CAD: "Dólares canadienses", JPY: "Yenes", CNY: "Yuanes", KRW: "Wones", CHF: "Francos suizos", AUD: "Dólares australianos" })
    property string clase: String(sis.lee("ondarc", "Calculadora", "clase", "moneda")); readonly property var unidades: clase === "moneda" ? Object.keys(nombres).filter(k => app.tasas && app.tasas.t[k]).map(k => [k, nombres[k], 1 / app.tasas.t[k]]) : (medidas[clase] || medidas.largo).l
    property string de: ""; property string a: ""
    function recuerda() { const p = String(sis.lee("ondarc", "Calculadora", clase, clase === "moneda" ? "USD COP" : "")).split(" "); de = p[0] || medidas[clase].l[0][0]; a = p[1] || medidas[clase].l[1][0] }
    function anota() { sis.pon("ondarc", "Calculadora", clase, de + " " + a) }
    Component.onCompleted: { recuerda(); forceActiveFocus() }
    Connections { target: app; function onActiveChanged() { if (app.active) h.forceActiveFocus() } }
    readonly property var u1: unidades.find(x => x[0] === de); readonly property var u2: unidades.find(x => x[0] === a)
    readonly property real sale: { if (!u1 || !u2) return NaN; const n = app.vale; if (clase !== "calor") return n * u1[2] / u2[2]; const c = de === "f" ? (n - 32) / 1.8 : de === "k" ? n - 273.15 : n; return a === "f" ? c * 1.8 + 32 : a === "k" ? c + 273.15 : c }
    function corto(n) { if (!isFinite(n)) return ""; const v = clase === "moneda" ? Number(n.toFixed(Math.abs(n) >= 1 ? 2 : 6)) : Number(n.toPrecision(8)); return app.dice(v) }
    readonly property string cuando: { if (!app.tasas) return ""; const d = new Date(app.tasas.en * 1000); return "Tasa del " + d.getDate() + " de " + ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"][d.getMonth()] }
    focus: true
    Keys.onPressed: e => { const m = { "*": "×", "x": "×", "X": "×", "/": "÷", "-": "−", ".": ",", "r": "√", "p": "π" }; const c = m[e.text] || e.text
        if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter || c === "=") app.toca("="); else if (e.key === Qt.Key_Backspace) app.toca("⌫"); else if (e.key === Qt.Key_Escape || e.key === Qt.Key_Delete) app.toca("C")
        else if (e.matches(StandardKey.Copy)) sis.ponTexto(app.dice(app.vale)); else if (e.matches(StandardKey.Paste)) pega.leeAhora(); else if (c === "(" || c === ")") { if (app.recien) { app.recien = false; app.cuenta = "" } app.cuenta += c } else if (/^[0-9,+×÷−^%√π]$/.test(c)) app.toca(c); else return
        e.accepted = true; const t = teclas.itemDe(c); if (t) t.late() }
    TextEdit { id: pega; visible: false; textFormat: TextEdit.PlainText; function leeAhora() { text = ""; paste(); let t = text.trim(); text = ""; t = /,\d+$/.test(t) || /^\d{1,3}(\.\d{3})+$/.test(t) ? t.replace(/\./g, "") : t.replace(/,(?=\d{3}\b)/g, "").replace(/\./g, ","); app.pon((app.recien ? "" : app.cuenta) + t.replace(/[^\d,+\-*\/×÷−^()%√π]/g, "")) } }
    component Tecla: Rectangle { id: t; property string c; property string voz: c; property int peso: 0; readonly property bool es: m.pressed
        function late() { golpe.restart() }
        Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 10; Layout.preferredHeight: 10; radius: 18; border.width: 1; border.color: peso === 2 ? "#66ffffff" : "#38ffffff"
        color: peso === 2 ? (m.containsMouse ? Qt.lighter(app.acento, 1.14) : app.acento) : peso === 1 ? (m.containsMouse ? "#59ffffff" : "#3dffffff") : m.containsMouse ? "#38ffffff" : "#1fffffff"; Behavior on color { ColorAnimation { duration: 120 } }
        scale: m.pressed ? 0.93 : 1; Behavior on scale { SpringAnimation { spring: 6; damping: 0.38 } } SequentialAnimation { id: golpe; NumberAnimation { target: t; property: "opacity"; to: 0.55; duration: 50 } NumberAnimation { target: t; property: "opacity"; to: 1; duration: 160 } }
        Accessible.role: Accessible.Button; Accessible.name: voz; Accessible.onPressAction: app.toca(c)
        Letra { anchors.centerIn: parent; color: t.peso === 2 ? "white" : "#fdf6f2"; text: t.c; font.pixelSize: t.peso === 0 ? 25 : 23; font.weight: Font.DemiBold; visible: t.c !== "⌫" } Glifo { visible: t.c === "⌫"; anchors.centerIn: parent; nombre: "borra"; tam: 25; grosor: 2 }
        MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: { app.toca(t.c); h.forceActiveFocus() } } }
    RowLayout { anchors { fill: parent; bottomMargin: 22 } spacing: 18
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 56; spacing: 12
            Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 122; radius: 22; color: "#26000000"; border.width: 1; border.color: "#33ffffff"; clip: true
                Flickable { id: fl; x: 20; y: 16; width: parent.width - 40; height: 34; contentWidth: Math.max(width, lc.implicitWidth); contentX: Math.max(0, lc.implicitWidth - width); interactive: contentWidth > width; clip: true; Letra { id: lc; width: fl.contentWidth; horizontalAlignment: Text.AlignRight; elide: Text.ElideNone; text: app.recien && app.pasado.length ? app.linda(app.pasado[0].c) + " =" : app.linda(app.cuenta); font.pixelSize: 21; opacity: app.recien ? 0.75 : 0.92 } }
                Letra { anchors { right: parent.right; left: parent.left; bottom: parent.bottom; margins: 20; bottomMargin: 12 } horizontalAlignment: Text.AlignRight; text: app.error ? app.error : app.dice(app.vale); font.pixelSize: app.error ? 19 : 42; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 18; font.weight: Font.DemiBold; opacity: app.recien || app.error || !app.cuenta ? 1 : 0.85; Accessible.role: Accessible.StaticText; Accessible.name: "Resultado: " + text } }
            GridLayout { id: teclas; Layout.fillWidth: true; Layout.fillHeight: true; columns: 5; rowSpacing: 9; columnSpacing: 9
                function itemDe(c) { for (let i = 0; i < children.length; i++) if (children[i].c === c) return children[i]; return null }
                Tecla { c: "C"; voz: "Borrar todo"; peso: 1 } Tecla { c: "()"; voz: "Paréntesis"; peso: 1 } Tecla { c: "%"; voz: "Por ciento"; peso: 1 } Tecla { c: "⌫"; voz: "Borrar"; peso: 1 } Tecla { c: "÷"; voz: "Dividir"; peso: 1 }
                Tecla { c: "√"; voz: "Raíz cuadrada"; peso: 1 } Tecla { c: "7" } Tecla { c: "8" } Tecla { c: "9" } Tecla { c: "×"; voz: "Por"; peso: 1 }
                Tecla { c: "^"; voz: "Elevado a"; peso: 1 } Tecla { c: "4" } Tecla { c: "5" } Tecla { c: "6" } Tecla { c: "−"; voz: "Menos"; peso: 1 }
                Tecla { c: "π"; voz: "Pi"; peso: 1 } Tecla { c: "1" } Tecla { c: "2" } Tecla { c: "3" } Tecla { c: "+"; voz: "Más"; peso: 1 }
                Tecla { c: "0"; Layout.columnSpan: 2; Layout.preferredWidth: 20 } Tecla { c: ","; voz: "Coma" } Tecla { c: "="; voz: "Igual"; peso: 2; Layout.columnSpan: 2; Layout.preferredWidth: 20 } } }
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 44; spacing: 12
            Rectangle { Layout.fillWidth: true; implicitHeight: co.implicitHeight + 32; radius: 22; color: "#1fffffff"; border.width: 1; border.color: "#38ffffff"
                component Elige: Rectangle { id: el; property string rot; property string que; signal toque(); Layout.fillWidth: true; implicitHeight: 34; radius: 12; color: ez.containsMouse ? "#40ffffff" : "#26ffffff"; border.width: activeFocus ? 2 : 1; border.color: activeFocus ? "#ffffff" : "#33ffffff"; activeFocusOnTab: true; Keys.onSpacePressed: toque(); Accessible.role: Accessible.ComboBox; Accessible.name: rot + ": " + que; Accessible.onPressAction: if (enabled) toque()
                    Letra { x: 13; width: parent.width - 38; text: el.que; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter } Glifo { anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } nombre: "adelante"; tam: 13; rotation: 90 } MouseArea { id: ez; anchors.fill: parent; hoverEnabled: true; onClicked: el.toque() } }
                ColumnLayout { id: co; x: 16; y: 16; width: parent.width - 32; spacing: 8
                    Elige { id: ec; rot: "Convertir"; que: h.clase === "moneda" ? "Monedas" : h.medidas[h.clase].dice; onToque: app.despliega(ec, [{ id: "moneda", dice: "Monedas" }].concat(Object.keys(h.medidas).map(k => ({ id: k, dice: h.medidas[k].dice }))), h.clase, id => { h.clase = id; sis.pon("ondarc", "Calculadora", "clase", id); h.recuerda(); h.forceActiveFocus() }) }
                    Letra { visible: h.clase === "moneda" && !app.tasas; Layout.fillWidth: true; wrapMode: Text.Wrap; text: app.sinTasas || "Trayendo las tasas de hoy"; font.pixelSize: 14; opacity: 0.94 }
                    RowLayout { visible: !!h.u1 && !!h.u2; Layout.fillWidth: true; Layout.topMargin: 4; spacing: 10
                        ColumnLayout { Layout.fillWidth: true; Layout.preferredWidth: 10; spacing: 6
                            Letra { Layout.fillWidth: true; text: app.dice(app.vale); font.pixelSize: 21; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 12; font.weight: Font.DemiBold } Elige { id: e1; rot: "De"; que: h.u1 ? h.u1[1] : ""; onToque: app.despliega(e1, h.unidades.map(x => ({ id: x[0], dice: x[1] })), h.de, id => { if (id === h.a) h.a = h.de; h.de = id; h.anota(); h.forceActiveFocus() }) } }
                        Botoncito { glifo: "vuelta"; dice: "Al revés"; Layout.alignment: Qt.AlignBottom; Layout.bottomMargin: 1; onToque: { const x = h.de; h.de = h.a; h.a = x; h.anota() } }
                        ColumnLayout { Layout.fillWidth: true; Layout.preferredWidth: 10; spacing: 6
                            Letra { Layout.fillWidth: true; text: h.corto(h.sale); font.pixelSize: 21; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 12; font.weight: Font.DemiBold } Elige { id: e2; rot: "A"; que: h.u2 ? h.u2[1] : ""; onToque: app.despliega(e2, h.unidades.map(x => ({ id: x[0], dice: x[1] })), h.a, id => { if (id === h.de) h.de = h.a; h.a = id; h.anota(); h.forceActiveFocus() }) } } }
                    Letra { visible: h.clase === "moneda" && !!app.tasas; Layout.fillWidth: true; wrapMode: Text.Wrap; text: h.cuando + ". El banco cobra algo distinto"; font.pixelSize: 12; opacity: 0.94 } } }
            RowLayout { Layout.fillWidth: true; Letra { Layout.fillWidth: true; text: "Lo que calculaste"; font.pixelSize: 15; font.weight: Font.DemiBold } Boton { visible: app.pasado.length > 0; dice: "Vaciar"; onToque: { app.pasado = []; app.guarda() } } }
            ListView { id: li; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6; model: app.pasado; boundsBehavior: Flickable.StopAtBounds
                delegate: Rectangle { id: f; required property var modelData; width: li.width; height: 56; radius: 16; color: z.containsMouse ? "#33ffffff" : "#1affffff"; Behavior on color { ColorAnimation { duration: 120 } } Accessible.role: Accessible.Button; Accessible.name: app.linda(modelData.c) + " = " + app.dice(modelData.v); Accessible.onPressAction: app.pon(modelData.c)
                    Letra { x: 14; y: 8; width: parent.width - 28; text: app.linda(f.modelData.c); font.pixelSize: 13; opacity: 0.94; horizontalAlignment: Text.AlignRight; elide: Text.ElideLeft } Letra { x: 14; y: 27; width: parent.width - 28; text: app.dice(f.modelData.v); font.pixelSize: 17; font.weight: Font.DemiBold; horizontalAlignment: Text.AlignRight }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: { app.pon(f.modelData.c); h.forceActiveFocus() } } }
                Letra { visible: !app.pasado.length; anchors.centerIn: parent; text: "Aquí quedan tus cuentas"; opacity: 0.94; font.pixelSize: 14 } } } }
}
