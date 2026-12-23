import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: [ Tarjeta { titulo: "Onda no recoge datos"
        Fila { dice: "Telemetría de Onda"; valor: "No existe" }
        Fila { dice: "Informes de KDE"; valor: "Apagados" }
        Fila { dice: "Informes de VS Code"; valor: "Apagados" } },
      Tarjeta { titulo: "Lo decide cada empresa"
        Fila { dice: "Chrome"; abajo: "Se cambia dentro de Chrome"; valor: "Google" }
        Fila { dice: "Steam y driver NVIDIA"; valor: "Valve y NVIDIA" } } ]
    derecha: Tarjeta { titulo: "Actualizaciones"
        Fila { dice: "Reiniciar a la fuerza"; valor: "Nunca" }
        Fila { dice: "Se instalan solas"; valor: "Seguridad y Chrome"; abajo: "Solo con el cargador conectado" }
        Fila { dice: "Lo demás"; valor: "Cuando tú quieras" }
        Fila { dice: "Actualizar todo ahora"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
}
