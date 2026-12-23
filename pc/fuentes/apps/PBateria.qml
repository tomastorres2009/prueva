import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.battery as Bateria
Hoja {
    id: h
    property string ruta: ""; property string limite: ""
    Bateria.BatteryControlModel { id: b }
    function leeLimite() { sis.corre("for f in /sys/class/power_supply/BAT*/charge_control_end_threshold; do [ -r $f ] && echo $f $(cat $f) && break; done", t => { const p = t.split(" "); h.ruta = p.length === 2 ? p[0] : ""; h.limite = p[1] || "" }) }
    function guarda(grupo, clave, v) { sis.pon("powerdevilrc", grupo, clave, v); sis.llama("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement", "reparseConfiguration", [], () => sis.llama("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement", "org.kde.Solid.PowerManagement", "refreshStatus")) }
    Component.onCompleted: leeLimite()
    readonly property var alCerrar: [{ id: "1", dice: "Suspender" }, { id: "64", dice: "Apagar pantalla" }, { id: "32", dice: "Bloquear" }, { id: "8", dice: "Apagar la PC" }, { id: "0", dice: "Nada" }]
    readonly property var minutos: [{ id: "120", dice: "2 minutos" }, { id: "300", dice: "5 minutos" }, { id: "600", dice: "10 minutos" }, { id: "1800", dice: "30 minutos" }]
    component Tiempo: FilaMenu { property string grupo; opciones: h.minutos; elegida: String(sis.lee("powerdevilrc", grupo + ">Display", "TurnOffDisplayIdleTimeoutSec", grupo === "AC" ? 600 : 300)); onElige: v => { elegida = v; h.guarda(grupo + ">Display", "TurnOffDisplayIdleTimeoutSec", Number(v)) } }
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
            Fila { dice: "Salud y consumo"; flecha: true; onToque: sis.abre(["kinfocenter", "kcm_energyinfo"]) } },
        Tarjeta { titulo: "Apagar la pantalla"
            Tiempo { dice: "Con batería"; grupo: "Battery" }
            Tiempo { dice: "Enchufada"; grupo: "AC" } }
    ]
    derecha: [
        Tarjeta { titulo: "Al cerrar la tapa"
            Tapa { dice: "Con batería"; grupo: "Battery" }
            Tapa { dice: "Enchufada"; grupo: "AC" } },
        Tarjeta { titulo: "Ahorro"
            Fila { dice: "Modo de la notebook"; valor: "En Rendimiento"; flecha: true; onToque: ventana.pagina = "rendimiento" }
            Fila { dice: "Más opciones de energía"; flecha: true; onToque: ventana.abreKde("kcm_powerdevilprofilesconfig") } }
    ]
}
