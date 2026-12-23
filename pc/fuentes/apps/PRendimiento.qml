import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.batterymonitor as Energia
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
Hoja {
    id: h
    property var ahora: ({})
    readonly property string rutaFps: sis.casa() + "/.config/plasma-workspace/env/onda-fps.sh"
    Energia.PowerProfilesControl { id: perfil; isSilent: true }
    Brillo.KeyboardBrightnessControl { id: teclas; isSilent: true }
    Timer { interval: 2500; running: h.visible; repeat: true; triggeredOnStart: true
        onTriggered: sis.corre("for d in /sys/class/hwmon/hwmon*; do case $(cat $d/name) in k10temp|coretemp|zenpower) echo cpu $(($(cat $d/temp1_input)/1000));; esac; done 2>/dev/null; awk '/MemTotal/{t=$2}/MemAvailable/{a=$2}END{print \"mem\",int((t-a)*100/t)}' /proc/meminfo; nvidia-smi --query-gpu=temperature.gpu,utilization.gpu,name --format=csv,noheader,nounits 2>/dev/null | awk -F', ' 'NF==3{print \"gpu\",$1; print \"uso\",$2; print \"nom\",$3}'; cut -d' ' -f1 /proc/loadavg | awk -v n=$(nproc) '{u=int($1*100/n); print \"car\",(u>100?100:u)}'",
            t => { const o = {}; t.split("\n").forEach(l => { const i = l.indexOf(" "); if (i > 0) o[l.slice(0, i)] = l.slice(i + 1) }); h.ahora = o }) }
    component Medidor: Fila { id: me; property real parte: 0; property string cifra
        Rectangle { width: 150; height: 6; radius: 3; color: "#33ffffff"; anchors.verticalCenter: parent ? parent.verticalCenter : undefined
            Rectangle { height: 6; radius: 3; width: 150 * Math.max(0.03, Math.min(1, me.parte)); color: me.parte > 0.85 ? "#ff6b6b" : "#ffab73"; Behavior on width { NumberAnimation { duration: 500; easing.type: Easing.OutCubic } } } }
        Letra { width: 46; horizontalAlignment: Text.AlignRight; text: me.cifra; font.weight: Font.DemiBold; font.pixelSize: 14 } }
    izquierda: [
        Tarjeta { titulo: "Modo de la notebook"
            Segmentos { Layout.fillWidth: true; Layout.bottomMargin: 9; visible: opciones.length > 0; elegida: perfil.activeProfile || ""
                opciones: (perfil.profiles || []).map(p => ({ id: p, dice: ({ "power-saver": "Silencioso", "balanced": "Equilibrado", "performance": "Turbo" })[p] || p })); onToque: p => perfil.setProfile(p) }
            Letra { visible: !perfil.profiles || !perfil.profiles.length; Layout.fillWidth: true; Layout.bottomMargin: 12; text: "Esta PC no informa modos de energía"; font.pixelSize: 14; opacity: 0.85 }
            Fila { dice: "Un modo para cada situación"; abajo: "Enchufada, con batería o batería baja"; flecha: true; onToque: ventana.abreKde("kcm_powerdevilprofilesconfig") } },
        Tarjeta { titulo: "Ahora"
            Medidor { visible: "gpu" in h.ahora; dice: "Gráfica"; parte: Number(h.ahora.gpu || 0) / 100; cifra: (h.ahora.gpu || "") + "°" }
            Medidor { visible: "uso" in h.ahora; dice: "Uso de la gráfica"; parte: Number(h.ahora.uso || 0) / 100; cifra: (h.ahora.uso || "0") + " %" }
            Medidor { visible: "cpu" in h.ahora; dice: "Procesador"; parte: Number(h.ahora.cpu || 0) / 100; cifra: (h.ahora.cpu || "") + "°" }
            Medidor { dice: "Uso del procesador"; parte: Number(h.ahora.car || 0) / 100; cifra: (h.ahora.car || "0") + " %" }
            Medidor { dice: "Memoria"; parte: Number(h.ahora.mem || 0) / 100; cifra: (h.ahora.mem || "0") + " %" }
            Fila { dice: "Ver todo en Rendimiento"; flecha: true; onToque: sis.abre(["plasma-systemmonitor"]) } }
    ]
    derecha: [
        Tarjeta { titulo: "Juegos"
            Fila { dice: "Modo Gaming"; valor: "Cambia todo el aspecto"; flecha: true; onToque: ventana.pagina = "modos" }
            FilaSi { dice: "Modo juego automático"; abajo: "En pantalla completa apaga el vidrio y el video"; archivo: "ondarc"; grupo: "Juegos"; clave: "auto"; defecto: true; onCambia: v => sis.ponOnda("Juegos", "auto", v) }
            Fila { dice: "Barra de juego"; valor: "Windows + G"; flecha: true; onToque: sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Barra") }
            FilaSi { dice: "Mostrar FPS en los juegos"; abajo: "Desde la próxima vez que entres"; puesto: sis.existe(h.rutaFps); onCambia: v => { puesto = v
                sis.corre(v ? "mkdir -p ~/.config/plasma-workspace/env && printf 'export MANGOHUD=1\\n' > ~/.config/plasma-workspace/env/onda-fps.sh" : "rm -f ~/.config/plasma-workspace/env/onda-fps.sh") } }
            Fila { visible: !!sis.programa("nvidia-settings"); dice: "Gráfica NVIDIA"; valor: h.ahora.nom || "Abrir su panel"; flecha: true; onToque: sis.abre(["nvidia-settings"]) }
            Fila { dice: "Steam"; valor: "Abrir"; flecha: true; onToque: sis.abre(["/usr/games/steam"]) }
            Fila { dice: "Controles de juego"; flecha: true; onToque: ventana.abreKde("kcm_gamecontroller") } },
        Tarjeta { titulo: "Teclado"; visible: teclas.isBrightnessAvailable
            Fila { dice: "Luces del teclado"; Deslizador { dice: "Luces del teclado"; pasos: Math.max(1, teclas.brightnessMax); valor: teclas.brightnessMax > 0 ? teclas.brightness / teclas.brightnessMax : 0; onSuelta: v => teclas.brightness = Math.round(v * teclas.brightnessMax) } } }
    ]
}
