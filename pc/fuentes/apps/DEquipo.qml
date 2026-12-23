import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: ({})
    Component.onCompleted: sis.corre("echo sb $(od -An -t u1 -j4 -N1 /sys/firmware/efi/efivars/SecureBoot-* 2>/dev/null); echo efi $([ -d /sys/firmware/efi ] && echo 1); echo tpm $(ls /sys/class/tpm 2>/dev/null | head -1); echo cif $(lsblk -no TYPE | grep -c crypt); echo aa $(cat /sys/module/apparmor/parameters/enabled 2>/dev/null); echo act $(ls /var/lib/unattended-upgrades /etc/apt/apt.conf.d/52onda 2>/dev/null | wc -l); echo cla $(grep -c '^passwd' /dev/null)",
        t => { const o = {}; t.split("\n").forEach(l => { const i = l.indexOf(" "); o[i < 0 ? l : l.slice(0, i)] = i < 0 ? "" : l.slice(i + 1) }); h.d = o })
    izquierda: [
        Tarjeta { titulo: "Arranque y disco"
            Fila { dice: "Arranque seguro"; abajo: h.d.sb === "1" ? "" : "Apagado para que funcione el driver de NVIDIA"; valor: h.d.sb === "1" ? "Activado" : h.d.efi ? "Desactivado" : "No disponible" }
            Fila { dice: "Chip de seguridad (TPM)"; valor: h.d.tpm ? "Presente" : "No encontrado" }
            Fila { dice: "Disco cifrado"; abajo: h.d.cif > 0 ? "" : "Se elige al instalar Onda"; valor: h.d.cif > 0 ? "Activado" : "Sin cifrar" } },
        Tarjeta { titulo: "Entrar a la PC"
            Fila { dice: "Contraseña"; flecha: true; onToque: app.abreKde("kcm_users") }
            Fila { dice: "Bloqueo automático"; flecha: true; onToque: sis.abre(["onda-ajustes", "bloqueo"]) } }
    ]
    derecha: Tarjeta { titulo: "Sistema"
        Fila { dice: "Parches de seguridad"; abajo: "Se instalan solos, enchufada"; valor: "Automáticos" }
        Fila { dice: "Apps en su propia caja"; abajo: "AppArmor limita lo que cada una puede tocar"; valor: h.d.aa === "Y" ? "Activado" : "Desactivado" }
        Fila { dice: "Firmware de la PC"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) }
        Fila { dice: "Revisar mi equipo"; flecha: true; onToque: sis.abre(["konsole", "--hold", "-e", "onda-revisar"]) } }
}
