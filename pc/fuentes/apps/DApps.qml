import QtQuick
import QtQuick.Layouts
Hoja { id: h
    izquierda: [
        Tarjeta { titulo: "De dónde vienen tus apps"
            Fila { dice: "Tienda de Onda"; valor: "Debian y Flathub" }
            Fila { dice: "Permisos de cada app"; abajo: "Cámara, archivos, red"; flecha: true; onToque: app.vaA("permisos") }
            Fila { dice: "Programas de Windows (.exe)"; abajo: "Se analizan al bajarlos. Ábrelos solo si confías en quien los hizo"; valor: "Con cuidado" } },
        Tarjeta { titulo: "Descargas"
            Fila { dice: "Analizar mis descargas"; Boton { dice: "Analizar"; enabled: app.estado.motor; onToque: { app.analiza([sis.casa() + "/Descargas"]); app.vaA("antivirus") } } } }
    ]
    derecha: Tarjeta { titulo: "Navegador"
        Fila { visible: sis.existe("/usr/bin/google-chrome-stable"); dice: "Páginas peligrosas en Chrome"; valor: "Navegación segura"; flecha: true; onToque: sis.abre(["google-chrome-stable", "chrome://settings/security"]) }
        Fila { dice: "Chrome se actualiza solo"; valor: "Sí" }
        Fila { dice: "Contraseñas filtradas"; flecha: true; onToque: sis.abre(sis.existe("/usr/bin/google-chrome-stable") ? ["google-chrome-stable", "chrome://password-manager/checkup"] : ["firefox-esr", "about:logins"]) } }
}
