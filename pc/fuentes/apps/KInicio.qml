import QtQuick
import QtQuick.Layouts
Flickable { id: h
    contentHeight: c.implicitHeight + 30; clip: true; boundsBehavior: Flickable.StopAtBounds
    property string parte: ""      // olvide, renueva o quita
    readonly property bool esperando: app.e.fase === "espera" || app.e.fase === "listo"
    component Secreta: Campo { Layout.fillWidth: true; tapado: true }
    component Dice: Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; lineHeight: 1.15 }
    ColumnLayout { id: c; width: parent.width - 6; spacing: 14
        Rectangle { visible: app.error !== ""; Layout.fillWidth: true; implicitHeight: er.implicitHeight + 22; radius: 14; color: "#4dc0392b"; border.width: 1; border.color: "#40ffffff"; Letra { id: er; x: 16; y: 11; width: parent.width - 32; wrapMode: Text.WordWrap; text: app.error; font.pixelSize: 14; Accessible.role: Accessible.AlertMessage } }

        // --- todavia no esta puesta ---
        Tarjeta { visible: app.lista && !app.e.si; titulo: "Protege tu contraseña"
            Dice { Layout.topMargin: 4; text: "Con esto, para cambiar la contraseña o el PIN de la PC hace falta un código que llega aquí, y después esperar una hora. Si no fuiste tú, lo cancelas a tiempo." }
            Dice { text: "Ponle a Códigos una contraseña propia, distinta a la de tu PC." }
            Secreta { id: nu; Layout.topMargin: 6; pista: "Contraseña para Códigos" }
            Secreta { id: nr; Layout.topMargin: 8; pista: "Otra vez"; onAcepta: pc.enfoca() }
            Secreta { id: pc; Layout.topMargin: 8; pista: "La contraseña de tu PC"; onAcepta: act.va() }
            Boton { id: act; function va() { if (!enabled) return; const k = nu.text; app.manda("activa", { nueva: k, contrasena: pc.text }, r => { if (r.error) return; nu.text = nr.text = pc.text = ""; app.clave = k; app.mira() }) }
                Layout.topMargin: 10; Layout.bottomMargin: 10; dice: nu.text && nr.text && nu.text !== nr.text ? "No son iguales" : "Ponerla"; fuerte: true; enabled: !app.ocupada && nu.text.length >= 6 && nu.text === nr.text && pc.text !== ""; onToque: va() } }

        // --- cerrada ---
        ColumnLayout { visible: app.e.si && !app.dentro; Layout.fillWidth: true; Layout.topMargin: 40; spacing: 14
            Image { Layout.alignment: Qt.AlignHCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda-codigos.svg"; sourceSize: Qt.size(176, 176); Layout.preferredWidth: 88; Layout.preferredHeight: 88 }
            Letra { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: app.e.fase === "codigo" ? "Te llegó un código" : "Códigos está cerrada"; font.pixelSize: 22; font.weight: Font.DemiBold }
            Secreta { id: en; Layout.fillWidth: false; Layout.preferredWidth: 320; Layout.alignment: Qt.AlignHCenter; pista: "Contraseña de Códigos"; Component.onCompleted: enfoca(); onAcepta: t => { if (!t) return; app.manda("abre", { clave: t }, r => { if (!r.error) app.clave = t; en.text = "" }) } }
            Boton { Layout.alignment: Qt.AlignHCenter; dice: app.ocupada ? "Abriendo…" : "Abrir"; fuerte: true; enabled: en.text !== "" && !app.ocupada; onToque: en.acepta(en.text) }
            Boton { visible: app.e.olvido === null || app.e.olvido === undefined; Layout.alignment: Qt.AlignHCenter; dice: "La olvidé"; onToque: h.parte = h.parte === "olvide" ? "" : "olvide" } }
        Tarjeta { visible: app.e.si && !app.dentro && (h.parte === "olvide" || typeof app.e.olvido === "number"); titulo: "Poner otra contraseña"
            Dice { Layout.topMargin: 4; text: typeof app.e.olvido !== "number" ? "Escribe la de tu PC. Por seguridad, la nueva se podrá poner dentro de un día." : app.e.olvido > 0 ? "Podrás poner otra " + app.rato(app.e.olvido) + "." : "Ya puedes poner otra." }
            Secreta { id: op; visible: typeof app.e.olvido !== "number"; Layout.topMargin: 6; pista: "La contraseña de tu PC"; onAcepta: t => app.manda("olvide", { contrasena: t }, r => { op.text = "" }) }
            Secreta { id: on; visible: app.e.olvido === 0; Layout.topMargin: 6; pista: "La nueva para Códigos"; onAcepta: t => app.manda("renueva", { nueva: t }, r => { if (!r.error) { app.clave = t; h.parte = ""; app.mira() } on.text = "" }) }
            RowLayout { Layout.topMargin: 10; Layout.bottomMargin: 10; spacing: 8
                Boton { visible: app.e.olvido === 0 || typeof app.e.olvido !== "number"; fuerte: true; dice: "Listo"; enabled: !app.ocupada && (app.e.olvido === 0 ? on.text.length >= 6 : op.text !== ""); onToque: app.e.olvido === 0 ? on.acepta(on.text) : op.acepta(op.text) }
                Boton { visible: typeof app.e.olvido === "number"; dice: "Cancelar, no fui yo"; onToque: app.manda("cancela") } } }

        // --- abierta: lo que llega ---
        Rectangle { visible: app.dentro && app.e.fase === "codigo" && !!app.e.codigo; Layout.fillWidth: true; implicitHeight: cc.implicitHeight + 36; radius: 22; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"
            ColumnLayout { id: cc; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 18 } spacing: 6
                RowLayout { Layout.fillWidth: true; Glifo { nombre: "candado"; tam: 18 } Letra { Layout.fillWidth: true; text: app.e.para || "Cambiar la contraseña"; font.weight: Font.DemiBold } Letra { text: "Vence en " + app.reloj(app.e.falta); font.pixelSize: 13 } }
                Letra { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 8; text: app.e.codigo ? app.e.codigo.slice(0, 3) + " " + app.e.codigo.slice(3) : ""; font.pixelSize: 46; font.weight: Font.DemiBold; font.letterSpacing: 5; Accessible.name: "Código " + (app.e.codigo || "").split("").join(" ") }
                RowLayout { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 6; spacing: 8; Boton { id: cb; dice: cbt.running ? "Copiado" : "Copiar"; fuerte: true; onToque: { oc.selectAll(); oc.copy(); cbt.restart() } Timer { id: cbt; interval: 1500 } } Boton { dice: "No fui yo"; onToque: app.manda("cancela", null, () => app.mira()) } }
                TextEdit { id: oc; visible: false; text: app.e.codigo || "" } } }
        Rectangle { visible: app.dentro && h.esperando; Layout.fillWidth: true; implicitHeight: ce.implicitHeight + 36; radius: 22; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"
            ColumnLayout { id: ce; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 18 } spacing: 10
                Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 18; font.weight: Font.DemiBold; text: app.e.fase === "listo" ? "Ya puedes cambiar tu contraseña" : "Podrás cambiar tu contraseña " + app.rato(app.e.falta) }
                Rectangle { visible: app.e.fase === "espera"; Layout.fillWidth: true; implicitHeight: 6; radius: 3; color: "#33ffffff"; Rectangle { height: 6; radius: 3; color: app.acento; width: parent.width * Math.max(0.02, 1 - app.e.falta / 3600) } }
                RowLayout { spacing: 8; Boton { visible: app.e.fase === "listo"; fuerte: true; dice: "Cambiarla"; onToque: sis.abre(["onda-ajustes", "usuario"]) } Boton { dice: "No fui yo, cancelar"; onToque: app.manda("cancela", null, () => app.mira()) } } } }
        ColumnLayout { visible: app.dentro && app.e.fase === ""; Layout.fillWidth: true; Layout.topMargin: 26; Layout.bottomMargin: 10; spacing: 8
            Glifo { Layout.alignment: Qt.AlignHCenter; nombre: "campana"; tam: 40; opacity: 0.9 }
            Letra { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: "No hay códigos"; font.pixelSize: 20; font.weight: Font.DemiBold }
            Letra { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Cuando pidas cambiar la contraseña en Ajustes, el código llega aquí." } }
        Tarjeta { visible: app.dentro && (app.e.vistos || []).length > 0; titulo: "Antes"
            Repeater { model: app.e.vistos || []; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.para || "Cambiar la contraseña"; valor: new Date(modelData.t * 1000).toLocaleString(Qt.locale("es_CO"), "d MMM, h:mm ap") } } }
        Tarjeta { visible: app.dentro; titulo: "Códigos"
            Fila { linea: false; dice: "Cambiar su contraseña"; flecha: true; onToque: h.parte = h.parte === "renueva" ? "" : "renueva" }
            Secreta { id: rn; visible: h.parte === "renueva"; Layout.bottomMargin: 10; pista: "La nueva, con 6 letras o más. Enter para guardar"; onAcepta: t => app.manda("renueva", { clave: app.clave, nueva: t }, r => { if (r.error) return; app.clave = t; h.parte = ""; rn.text = "" }) }
            Fila { dice: "Quitar la protección"; abajo: app.e.fase === "listo" ? "Cambiar la contraseña volverá a ser inmediato" : "También pide código y una hora"; flecha: true
                onToque: { if (app.e.fase === "listo") app.manda("apaga", { clave: app.clave }, r => { if (!r.error) app.clave = "" }); else h.parte = h.parte === "quita" ? "" : "quita" } }
            ColumnLayout { visible: h.parte === "quita" && app.e.fase !== "listo"; Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 8
                Secreta { id: qp; visible: app.e.fase === ""; pista: "La contraseña de tu PC. Enter para pedir el código"; onAcepta: t => app.manda("pide", { contrasena: t, para: "Quitar la protección" }, r => { qp.text = ""; if (!r.error) app.mira() }) }
                Campo { id: qc; visible: app.e.fase === "codigo"; Layout.fillWidth: true; pista: "Escribe el código de arriba"; onAcepta: t => app.manda("confirma", { codigo: t }, r => { qc.text = ""; app.mira() }) }
                Dice { visible: app.e.fase === "espera"; text: "Podrás quitarla " + app.rato(app.e.falta) + "." } } } }
}
