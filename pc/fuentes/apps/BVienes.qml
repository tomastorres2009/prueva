import QtQuick
import QtQuick.Layouts
// Donde quedo cada cosa de Windows. Se abre con el mismo buscador del menu de inicio, asi esta lista y la busqueda nunca dicen cosas distintas.
Hoja { id: h
    function abre(n) { app.nota = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/busca.py", "exacto", n], t => { try { const r = JSON.parse(t); if (r.error) app.nota = r.error } catch (e) { app.nota = "No se pudo abrir" } }) }
    component Lista: Tarjeta { id: l; property var cosas: []
        Repeater { model: l.cosas; Fila { required property var modelData; required property int index; linea: index > 0; flecha: true; dice: modelData[0]; valor: modelData[1]; onToque: h.abre(modelData[2] || modelData[0]) } } }
    arriba: Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: 0.94; text: app.nota || "Toca una para abrirla. En Inicio también puedes escribir el nombre de siempre y sale la de aquí." }
    izquierda: [
        Lista { titulo: "Programas"; cosas: [["Explorador de archivos", "Archivos"], ["Administrador de tareas", "Tareas"], ["Microsoft Store", "Tienda"], ["Word", "Writer"], ["Excel", "Calc"], ["PowerPoint", "Impress"], ["Bloc de notas", "Notas"], ["Paint", "Pizarra"], ["Símbolo del sistema", "Terminal"], ["Copilot", "Esparki"]] },
        Lista { titulo: "Tu ASUS"; cosas: [["Armoury Crate", "Centro de tu PC"], ["Aura", "Luces"], ["Game Bar", "Gaming"]] } ]
    derecha: [
        Lista { titulo: "Ajustes"; cosas: [["Panel de control", "Ajustes"], ["Windows Update", "Actualizaciones"], ["Agregar o quitar programas", "Apps"], ["Administrador de dispositivos", "Mi equipo"], ["Enlace Móvil", "Mi celular"], ["Solucionar problemas", "Arreglar un problema"]] },
        Lista { titulo: "Cuidar la PC"; cosas: [["Windows Defender", "Antivirus"], ["Restaurar sistema", "Volver atrás"], ["Copia de seguridad", "Copias"], ["Liberador de espacio", "Limpieza"], ["Visor de eventos", "Historial"]] },
        Tarjeta { titulo: "Teclas que ya te sabes"
            Fila { linea: false; dice: "Windows + E"; valor: "Archivos" } Fila { dice: "Windows + V"; valor: "Lo copiado" } Fila { dice: "Windows + L"; valor: "Bloquear" } Fila { dice: "Windows + Mayús + S"; valor: "Recortar" } Fila { dice: "Ctrl + Mayús + Esc"; valor: "Tareas" } } ]
}
