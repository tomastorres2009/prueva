import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.20"
        Repeater { model: ["Los atajos de Windows completos: Windows + E, S, A, N, H, Tab y las flechas", "¿Vienes de Windows? Dónde quedó cada cosa, y la abre", "Ver y manejar esta PC desde el navegador del celular, con un código", "Busca en Inicio por el nombre de Windows: Paint, Panel de control, cmd", "Pizarra con texto, figuras rellenas y copiar", "Si algo falla, «Onda para reparar» en el menú de encendido", "Las teclas AURA y Armoury de tu notebook ASUS funcionan", "Elige qué gráfica trabaja y cuánta potencia usa", "Cada juego con su modo, que se pone solo", "Dos núcleos: si uno falla con tu equipo, entras con el otro", "Si la gráfica no arranca, igual llegas al escritorio", "Si no despierta bien, deja de dormirse y te avisa", "60 Hz sin cargador, para que la batería dure más", "El brillo no cambia: Onda prueba otra forma", "Avisa cuando un disco empieza a fallar", "Manda las fallas con un código, aunque no haya internet", "Ajustes como recién instalados, y volver a los de antes", "El reloj de la barra ya no se atrasa", "Las apps del celular en la PC, con Android", "Desbloquear la PC con tu celular", "Contestar mensajes desde la isla", "Todo esto también por voz y con el comando onda"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.pagina = "equipo" } } } ]
}
