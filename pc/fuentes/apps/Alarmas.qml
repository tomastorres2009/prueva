import QtQuick
import QtQuick.Window
// Alarmas. Las despierta el sistema: suenan aunque esta ventana este cerrada.
Ventana { id: app
    readonly property var ventana: app   // lo que se dibuja aqui mismo (botones) la busca con este nombre
    nombre: "Alarmas"; prefijo: "L"; lado: false; buscador: ""; width: 860; height: 620; tapa: !!suena
    property var l: null; property var suena: null; property string error: ""; property string dicho: ""
    readonly property bool h24: String(sis.lee("ondarc", "Hora", "h24", false)) === "true"
    readonly property var dia: ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    function manda(a, cb) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/alarmas.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No pude hacerlo" } } error = r.error || ""; if (cb) cb(r) }) }
    function trae(cb) { manda(["lista"], r => { if (r.l) l = r.l; if (cb) cb() }) }
    function guarda(a) { manda(["pon", JSON.stringify(a)], r => { if (!r.error && a.si) { dicho = "Suena " + falta(r.falta); calla.restart() } trae() }) }
    Timer { id: calla; interval: 5000; onTriggered: app.dicho = "" }
    function hora(h, m) { return h24 ? String(h).padStart(2, "0") + ":" + String(m).padStart(2, "0") : ((h + 11) % 12 + 1) + ":" + String(m).padStart(2, "0") }
    function lado12(h) { return h24 ? "" : h < 12 ? "a. m." : "p. m." }
    function dias(d) { const s = d.join(""); return !d.length ? "Una sola vez" : s === "0123456" ? "Todos los días" : s === "01234" ? "De lunes a viernes" : s === "56" ? "Fines de semana" : d.map(x => dia[x]).join(", ") }
    function falta(n) { if (n === null || n === undefined) return ""; const d = Math.floor(n / 1440), h = Math.floor(n / 60) % 24, m = n % 60; const p = []; if (d) p.push(d + (d === 1 ? " día" : " días")); if (h) p.push(h + " h"); if (m && !d) p.push(m + " min"); return p.length ? "en " + p.join(" y ") : "en menos de un minuto" }
    function abre(p) { if (!p.startsWith("suena-")) { trae(); return } trae(() => { const id = p.slice(6); suena = (l || []).find(x => x.id === id) || { id: id, h: new Date().getHours(), m: new Date().getMinutes(), nombre: "" }; if (visibility === Window.Minimized) showNormal() }) }
    function apaga(min) { const id = suena.id; suena = null; manda(min ? ["pospone", id, String(min)] : ["calla", id], () => { if (min) { dicho = "Vuelve a sonar en " + min + " minutos"; calla.restart() } trae() }) }
    Component.onCompleted: abre(paginaInicial)
    Connections { target: puerta; function onPide(p) { app.abre(p) } }
    onClosing: if (suena) manda(["calla", suena.id])
    Timer { interval: 20000; repeat: true; running: app.visible; onTriggered: app.trae() }
    // Sonando: ocupa la ventana, con lo unico que hace falta a esa hora
    Item { visible: !!app.suena; anchors.fill: parent; focus: visible; Keys.onReturnPressed: app.apaga(0); Keys.onSpacePressed: app.apaga(10)
        Column { anchors.centerIn: parent; spacing: 10
            Item { width: 130; height: 130; anchors.horizontalCenter: parent.horizontalCenter
                Repeater { model: app.quieto ? 0 : 3; Rectangle { required property int index; anchors.centerIn: parent; width: 96; height: 96; radius: 48; color: "transparent"; border.width: 2; border.color: "#ffffff"; opacity: 0; SequentialAnimation on scale { running: !!app.suena; loops: Animation.Infinite; PauseAnimation { duration: index * 500 } NumberAnimation { from: 1; to: 2.1; duration: 1500; easing.type: Easing.OutCubic } PauseAnimation { duration: 1000 - index * 500 } } SequentialAnimation on opacity { running: !!app.suena; loops: Animation.Infinite; PauseAnimation { duration: index * 500 } NumberAnimation { from: 0.5; to: 0; duration: 1500 } PauseAnimation { duration: 1000 - index * 500 } } } }
                Loseta { id: ca; anchors.centerIn: parent; lado: 96; glifo: "alarma"; tono: "#d08a16"; SequentialAnimation on rotation { running: !!app.suena && !app.quieto; loops: Animation.Infinite; NumberAnimation { to: 11; duration: 70 } NumberAnimation { to: -11; duration: 130 } NumberAnimation { to: 9; duration: 120 } NumberAnimation { to: 0; duration: 80 } PauseAnimation { duration: 650 } } } }
            Letra { anchors.horizontalCenter: parent.horizontalCenter; text: app.suena ? app.suena.nombre || "Alarma" : ""; font.pixelSize: 24; font.weight: Font.DemiBold }
            Letra { anchors.horizontalCenter: parent.horizontalCenter; text: app.suena ? app.hora(app.suena.h, app.suena.m) + " " + app.lado12(app.suena.h) : ""; font.pixelSize: 58; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
            Row { anchors.horizontalCenter: parent.horizontalCenter; topPadding: 16; spacing: 14
                Boton { implicitWidth: 190; implicitHeight: 54; radius: 27; dice: "Posponer 10 minutos"; onToque: app.apaga(10) } Boton { implicitWidth: 190; implicitHeight: 54; radius: 27; dice: "Apagar"; fuerte: true; onToque: app.apaga(0) } } } }
}
