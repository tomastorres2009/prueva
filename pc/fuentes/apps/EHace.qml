import QtQuick
import QtQuick.Layouts
Hoja { id: h
    component Grupo: Tarjeta { id: g; property var frases: []
        Repeater { model: g.frases; Fila { required property string modelData; dice: modelData; flecha: true; onToque: { app.pagina = ""; app.dile("Escribe", [modelData]) } } } }
    arriba: Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.9; text: "Toca una para probarla. Antes de instalar, borrar o apagar siempre pregunta." }
    izquierda: [ Grupo { titulo: "Apps"; frases: ["Abre WhatsApp", "Instala Spotify", "Cierra Chrome", "Añade Steam a la pantalla de inicio"] }, Grupo { titulo: "Buscar y oír"; frases: ["Busca recetas de arepas en YouTube", "Pon música para estudiar", "Busca en mis archivos tarea"] }, Grupo { titulo: "Sin estorbarte"; frases: ["Abre Spotify por debajo", "Instala Discord, no me lo muestres en pantalla", "Te autorizo a todo", "Trabaja siempre por debajo"] }, Grupo { titulo: "Tiempo"; frases: ["Pon un temporizador de 10 minutos", "Recuérdame en una hora tomar agua", "Anota comprar pilas"] } ]
    derecha: [ Grupo { titulo: "Tu PC"; frases: ["Sube el volumen al 60", "Activa la luz nocturna", "Modo turbo", "¿Qué tan caliente está la PC?"] }, Grupo { titulo: "Ventanas"; frases: ["Muéstrame el escritorio", "Muéstrame las ventanas", "Toma una captura"] }, Grupo { titulo: "Cuidarla"; frases: ["Busca virus en mi PC", "Busca actualizaciones", "Vacía la papelera"] } ]
}
