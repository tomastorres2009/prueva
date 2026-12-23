import QtQuick
import QtQuick.Layouts
Hoja { id: h
    izquierda: [
        Tarjeta { titulo: "De dónde vienen tus apps"
            Fila { dice: "Tienda de Onda"; valor: "Debian y Flathub" }
            Fila { dice: "Permisos de cada app"; abajo: "Cámara, archivos, red"; flecha: true; onToque: sis.abre(["systemsettings", "kcm_app-permissions"]) }
            Fila { dice: "Programas de Windows (.exe)"; abajo: "Se analizan al bajarlos. Ábrelos solo si confías en quien los hizo"; valor: "Con cuidado" } },
        Tarjeta { titulo: "Descargas"
            Fila { dice: "Analizar mis descargas"; Boton { dice: "Analizar"; enabled: app.estado.motor; onToque: { app.analiza([sis.casa() + "/Descargas"]); app.pagina = "antivirus" } } } }
    ]
    derecha: Tarjeta { titulo: "Navegador"
        Fila { dice: "Páginas peligrosas en Chrome"; valor: "Navegación segura"; flecha: true; onToque: sis.abre(["google-chrome-stable", "chrome://settings/security"]) }
        Fila { dice: "Chrome se actualiza solo"; valor: "Sí" }
        Fila { dice: "Contraseñas filtradas"; flecha: true; onToque: sis.abre(["google-chrome-stable", "chrome://password-manager/checkup"]) } }
}
