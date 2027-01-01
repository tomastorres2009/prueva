import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.battery as Bateria
Hoja {
    id: h
    property string ruta: ""; property string limite: ""
    Bateria.BatteryControlModel { id: b }
    function leeLimite() { sis.corre("for f in /sys/class/power_supply/BAT*/charge_control_end_threshold; do [ -r $f ] && echo $f $(cat $f) && break; done", t => { const p = t.split(" "); h.ruta = p.length === 2 ? p[0] : ""; h.limite = p[1] || "" }) }
    function guarda(grupo, clave, v) { sis.pon("powerdevilrc", grupo, clave, v); sis.llama("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement", "reparseConfiguration", [], () => sis.llama("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement", "refreshStatus")) }
    property bool salud: false; property var pila: ({ salud: 0, ciclos: 0, vatios: 0, cabe: 0, nueva: 0 }); onSaludChanged: leePila()
    function leePila() { sis.corre("cd $(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1) 2>/dev/null && for x in energy_full energy_full_design charge_full charge_full_design voltage_min_design cycle_count power_now current_now voltage_now; do echo $x $(cat $x 2>/dev/null); done", t => { const o = {}; t.split("\n").forEach(l => { const p = l.split(" "); o[p[0]] = Number(p[1] || 0) }); const k = o.voltage_min_design / 1e12; const a = o.energy_full / 1e6 || o.charge_full * k, n = o.energy_full_design / 1e6 || o.charge_full_design * k; h.pila = { salud: n ? Math.min(100, Math.round(a / n * 100)) : 0, ciclos: o.cycle_count, vatios: o.power_now / 1e6 || o.current_now * o.voltage_now / 1e12, cabe: a, nueva: n } }) }
    Timer { interval: 3000; repeat: true; running: h.salud; onTriggered: h.leePila() }
    property var gasto: []; property string desde: ""
    function leeGasto() { sis.corre("cat ${XDG_RUNTIME_DIR}/onda-gasto.json 2>/dev/null", t => { try { const g = JSON.parse(t); const s = Object.values(g.l).reduce((a, b) => a + b, 0); h.gasto = s < 1 ? [] : Object.keys(g.l).map(k => ({ n: k, v: g.l[k] / s })).filter(x => x.v >= 0.02).sort((a, b) => b.v - a.v).slice(0, 7); h.desde = Qt.formatTime(new Date(g.desde * 1000), "h:mm ap") + ", bajó " + Math.max(0, g.carga - g.ahora) + " %" } catch (e) { h.gasto = [] } }) }
    Timer { interval: 30000; repeat: true; running: true; onTriggered: h.leeGasto() }
    property bool rapida: false; function leeRapida() { sis.corre("kscreen-doctor -j", t => { try { h.rapida = JSON.parse(t).outputs.some(o => o.enabled && /^(eDP|LVDS|DSI)/.test(o.name) && o.modes.some(m => m.refreshRate > 75)) } catch (e) {} }) }
    property var duerme: ({ plan: "", fallos: 0, sabido: false }); property bool probando: false; property string notaDuerme: ""; function leeDuerme() { sis.corre("/usr/lib/onda/duerme.py estado", t => { try { h.duerme = JSON.parse(t) } catch (e) {} }) }
    Component.onCompleted: { leeRapida(); leeDuerme(); leeLimite(); leeGasto() }
    readonly property var alCerrar: [{ id: "1", dice: "Suspender" }, { id: "64", dice: "Apagar pantalla" }, { id: "32", dice: "Bloquear" }, { id: "8", dice: "Apagar la PC" }, { id: "0", dice: "Nada" }]
    readonly property var minutos: [{ id: "120", dice: "2 minutos" }, { id: "300", dice: "5 minutos" }, { id: "600", dice: "10 minutos" }, { id: "1800", dice: "30 minutos" }]
    component Tiempo: FilaMenu { property string grupo; opciones: h.minutos; elegida: String(sis.lee("powerdevilrc", grupo + ">Display", "TurnOffDisplayIdleTimeoutSec", grupo === "AC" ? 600 : 300)); onElige: v => { elegida = v; h.guarda(grupo + ">Display", "TurnOffDisplayIdleTimeoutSec", Number(v)) } }
    component Modo: FilaMenu { property string grupo; opciones: [{ id: "", dice: "No cambiar" }, { id: "power-saver", dice: "Silencioso" }, { id: "balanced", dice: "Equilibrado" }, { id: "performance", dice: "Turbo" }]; elegida: String(sis.lee("powerdevilrc", grupo + ">Performance", "PowerProfile", grupo === "LowBattery" ? "power-saver" : "")); onElige: v => { elegida = v; h.guarda(grupo + ">Performance", "PowerProfile", v) } }
    component Duerme: FilaMenu { property string grupo; opciones: [{ id: "0", dice: "Nunca" }, { id: "300", dice: "A los 5 minutos" }, { id: "600", dice: "A los 10 minutos" }, { id: "900", dice: "A los 15 minutos" }, { id: "1800", dice: "A los 30 minutos" }, { id: "3600", dice: "A la hora" }]; elegida: Number(sis.lee("powerdevilrc", grupo + ">SuspendAndShutdown", "AutoSuspendAction", 1)) === 0 ? "0" : String(sis.lee("powerdevilrc", grupo + ">SuspendAndShutdown", "AutoSuspendIdleTimeoutSec", grupo === "AC" ? 900 : 600))
        onElige: v => { elegida = v; h.guarda(grupo + ">SuspendAndShutdown", "AutoSuspendAction", v === "0" ? 0 : 1); if (v !== "0") h.guarda(grupo + ">SuspendAndShutdown", "AutoSuspendIdleTimeoutSec", Number(v)) } }
    component Tapa: FilaMenu { property string grupo; opciones: h.alCerrar; elegida: String(sis.lee("powerdevilrc", grupo + ">SuspendAndShutdown", "LidAction", 1)); onElige: v => { elegida = v; h.guarda(grupo + ">SuspendAndShutdown", "LidAction", Number(v)) } }
    arriba: Rectangle { visible: b.hasBatteries; Layout.fillWidth: true; Layout.preferredHeight: 82; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Letra { id: por; x: 20; text: b.percent + " %"; font.pixelSize: 44; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: por.right; leftMargin: 18; right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } spacing: 9
            Letra { text: b.pluggedIn ? (b.percent >= 99 ? "Completa" : "Cargando") : "Sin enchufar"; font.pixelSize: 14 }
            Rectangle { width: parent.width; height: 9; radius: 4.5; color: "#40ffffff"; Rectangle { height: 9; radius: 4.5; width: parent.width * b.percent / 100; color: b.percent <= 20 ? "#ff6b6b" : "#6fcf5f"; Behavior on width { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } } } } } }
    izquierda: [
        Tarjeta { titulo: "Cuidar la batería"
            FilaMenu { visible: h.ruta !== ""; dice: "Límite de carga"; abajo: "Alarga la vida si la usas enchufada"; elegida: h.limite; opciones: [{ id: "60", dice: "60 %" }, { id: "80", dice: "80 %" }, { id: "100", dice: "Sin límite" }]
                // La ruta la arma el sistema y el numero sale de la lista: nada escrito a mano llega a la orden con permisos.
                onElige: v => { if (["60", "80", "100"].indexOf(v) < 0 || !/^\/sys\/class\/power_supply\/BAT\d+\/charge_control_end_threshold$/.test(h.ruta)) return
                    sis.corre("pkexec /bin/sh -c 'echo \"w " + h.ruta + " - - - - " + v + "\" > /etc/tmpfiles.d/onda-bateria.conf && systemd-tmpfiles --create /etc/tmpfiles.d/onda-bateria.conf'", () => h.leeLimite()) } }
            Fila { visible: h.ruta === ""; dice: "Límite de carga"; valor: "Esta PC no lo permite" }
            Fila { dice: "Salud y consumo"; flecha: true; onToque: h.salud = !h.salud }
            Pliegue { abierto: h.salud
                Fila { visible: h.pila.salud > 0; dice: "Salud"; abajo: h.pila.salud >= 80 ? "Como nueva" : h.pila.salud >= 60 ? "Dura menos que al comprarla" : "Ya convendría cambiarla"; valor: h.pila.salud + " %" }
                Fila { visible: h.pila.ciclos > 0; dice: "Cargas completas"; valor: String(h.pila.ciclos) }
                Fila { visible: h.pila.vatios > 0; dice: b.pluggedIn ? "Está entrando" : "Está gastando"; valor: h.pila.vatios.toFixed(1).replace(".", ",") + " W" }
                Fila { visible: h.pila.cabe > 0; dice: "Le cabe ahora"; valor: h.pila.cabe.toFixed(0) + " de " + h.pila.nueva.toFixed(0) + " Wh" } } },
        Tarjeta { titulo: "Apagar la pantalla"
            Tiempo { dice: "Con batería"; grupo: "Battery" }
            Tiempo { dice: "Enchufada"; grupo: "AC" }
            FilaSi { visible: h.rapida; dice: "60 Hz sin cargador"; abajo: "La pantalla gasta menos. Al enchufar vuelve sola"; archivo: "ondarc"; grupo: "Bateria"; clave: "hz60"; onCambia: sis.corre("systemctl --user restart onda-cuida") } }
    ]
    derecha: [
        Tarjeta { visible: b.hasBatteries; titulo: "Quién la gasta"
            Repeater { model: h.gasto; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.n; valor: Math.round(modelData.v * 100) + " %"; Rectangle { width: 90; height: 7; radius: 3.5; color: "#33ffffff"; anchors.verticalCenter: parent.verticalCenter; Rectangle { height: 7; radius: 3.5; width: parent.width * modelData.v; color: "#6fcf5f" } } } }
            Fila { linea: h.gasto.length > 0; dice: h.gasto.length ? "Desde las " + h.desde : "Aún no hay datos"; abajo: h.gasto.length ? "Se calcula por el procesador que usa cada uno" : "Desenchúfala un rato y míralo aquí" } },
        Tarjeta { visible: h.duerme.plan !== ""; titulo: h.duerme.sabido && !h.duerme.fallos ? "Dormir en tu modelo" : "Esta PC no despertó bien"
            Fila { linea: false; dice: ({ nucleo: "Estoy probando con otro núcleo", pantalla: "Se bloquea en vez de dormirse", mira: "Si pasa otra vez, dejo de dormirla" })[h.duerme.plan] || ""; abajo: h.notaDuerme || (h.duerme.fallos ? (h.duerme.fallos > 1 ? "Falló " + h.duerme.fallos + " veces" : "Falló una vez") : "Con solo NVIDIA, a veces la pantalla no vuelve")
                Boton { visible: h.duerme.plan !== "pantalla"; dice: "Olvidar"; onToque: sis.ejecuta(["pkexec", "/usr/lib/onda/duerme.py", "normal"], () => h.leeDuerme()) }
                Boton { visible: h.duerme.plan === "pantalla"; dice: h.probando ? "¿Seguro?" : "Probar"; onToque: { if (!h.probando) { h.probando = true; return } h.probando = false; h.notaDuerme = "Se duerme y vuelve sola en 20 segundos"; sis.ejecuta(["pkexec", "/usr/lib/onda/duerme.py", "prueba"], t => { try { h.notaDuerme = JSON.parse(t).error || "Entra con tu clave para confirmar que volvió" } catch (e) { h.notaDuerme = "" } h.leeDuerme() }) } } }
            Letra { visible: h.probando; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; text: "Guarda lo que tengas abierto. Si la pantalla queda negra más de un minuto, mantén el botón de encendido 10 segundos: Onda lo anota y no la vuelve a dormir." } },
        Tarjeta { titulo: "Al cerrar la tapa"
            Tapa { dice: "Con batería"; grupo: "Battery" }
            Tapa { dice: "Enchufada"; grupo: "AC" } },
        Tarjeta { titulo: "Modo según la carga"
            Fila { linea: false; dice: "Modo de ahora"; abajo: "Silencioso, Equilibrado o Turbo"; flecha: true; onToque: ventana.irA("k-pc") }
            Modo { dice: "Enchufada"; grupo: "AC" } Modo { visible: b.hasBatteries; dice: "Con batería"; grupo: "Battery" } Modo { visible: b.hasBatteries; dice: "Con poca batería"; grupo: "LowBattery" } },
        Tarjeta { titulo: "Dormirse sola"
            Duerme { dice: "Con batería"; visible: b.hasBatteries; grupo: "Battery" } Duerme { dice: "Enchufada"; grupo: "AC" }
            FilaMenu { dice: "El botón de encendido"; opciones: [{ id: "16", dice: "Preguntar qué hacer" }, { id: "1", dice: "Suspender" }, { id: "8", dice: "Apagar" }, { id: "32", dice: "Bloquear" }, { id: "0", dice: "Nada" }]; elegida: String(sis.lee("powerdevilrc", "AC>SuspendAndShutdown", "PowerButtonAction", 16)); onElige: v => { elegida = v; ["AC", "Battery", "LowBattery"].forEach(g => h.guarda(g + ">SuspendAndShutdown", "PowerButtonAction", Number(v))) } } },
        Tarjeta { visible: b.hasBatteries; titulo: "Cuando queda poca"
            FilaMenu { dice: "Avisar cuando quede"; opciones: [10, 15, 20, 25, 30].map(x => ({ id: String(x), dice: x + " %" })); elegida: String(sis.lee("powerdevilrc", "BatteryManagement", "BatteryLowLevel", 10)); onElige: v => { elegida = v; h.guarda("BatteryManagement", "BatteryLowLevel", Number(v)) } }
            FilaMenu { dice: "Al llegar a 5 %"; opciones: [{ id: "1", dice: "Suspender" }, { id: "8", dice: "Apagar la PC" }, { id: "0", dice: "Solo avisar" }]; elegida: String(sis.lee("powerdevilrc", "BatteryManagement", "BatteryCriticalAction", 1)); onElige: v => { elegida = v; h.guarda("BatteryManagement", "BatteryCriticalAction", Number(v)) } } }
    ]
}
